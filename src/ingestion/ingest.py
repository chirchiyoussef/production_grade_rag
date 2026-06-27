# src/ingestion/ingest.py
import re
import yaml
from pathlib import Path
from pypdf import PdfReader
from bs4 import BeautifulSoup
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from qdrant_client import QdrantClient
from qdrant_client.http import models

class DataIngestionPipeline:
    def __init__(self, config_path: str = "config/config.yaml"):
        with open(config_path, "r") as f:
            self.config = yaml.safe_load(f)
            
        self.ingest_cfg = self.config["ingestion"]
        self.retrieval_cfg = self.config["retrieval"]
        
        self.embeddings_model = OllamaEmbeddings(model=self.retrieval_cfg['embedding_model'])
        self.client = QdrantClient(host=self.retrieval_cfg["host"], port=self.retrieval_cfg["port"])
        
    def clean_text(self, text: str) -> str:
        """Removes excessive whitespace, messy page breaks, and control symbols."""
        text = re.sub(r'\s+', ' ', text)  # Collapse multiple spaces/newlines
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\xff]', '', text)  # Strip control characters
        return text.strip()

    def init_storage(self):
        """Initializes a collection supporting named dense AND sparse vectors."""
        collection_name = self.retrieval_cfg["collection_name"]
        dim = self.retrieval_cfg["embedding_dim"]
        
        collections = self.client.get_collections().collections
        if any(c.name == collection_name for c in collections):
            print(f"Collection '{collection_name}' exists. Re-creating to enable true Hybrid indexes...")
            self.client.delete_collection(collection_name)
            
        # Create dual-index layout for dynamic hybrid queries
        self.client.create_collection(
            collection_name=collection_name,
            vectors_config={
                "dense": models.VectorParams(size=dim, distance=models.Distance.COSINE)
            },
            sparse_vectors_config={
                "sparse": models.SparseVectorParams(modifier=models.Modifier.IDF)
            }
        )
        print("Hybrid Qdrant collection initialized.")

    def parse_pdf(self, file_path: Path) -> list[dict]:
        print(f"Parsing & Cleaning PDF: {file_path.name}")
        reader = PdfReader(file_path)
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.ingest_cfg["chunk_size"],
            chunk_overlap=self.ingest_cfg["chunk_overlap"]
        )
        chunks = []
        for page_num, page in enumerate(reader.pages, start=1):
            text = self.clean_text(page.extract_text() or "")
            if not text: continue
            for chunk in splitter.split_text(text):
                chunks.append({"text": chunk, "metadata": {"source": file_path.name, "page": page_num}})
        return chunks

    def parse_html(self, file_path: Path) -> list[dict]:
        print(f"Parsing & Cleaning HTML: {file_path.name}")
        with open(file_path, "r", encoding="utf-8") as f:
            soup = BeautifulSoup(f.read(), "html.parser")
        text = self.clean_text(soup.get_text(separator=" "))
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.ingest_cfg["chunk_size"],
            chunk_overlap=self.ingest_cfg["chunk_overlap"]
        )
        return [{"text": chunk, "metadata": {"source": file_path.name, "page": "N/A (HTML)"}} for chunk in splitter.split_text(text)]

    def run_pipeline(self, data_dir: str = "data"):
        self.init_storage()
        data_path = Path(data_dir)
        all_chunks = []
        
        for file_path in data_path.iterdir():
            if file_path.suffix.lower() in self.ingest_cfg["allowed_extensions"]:
                if file_path.suffix.lower() == ".pdf":
                    all_chunks.extend(self.parse_pdf(file_path))
                else:
                    all_chunks.extend(self.parse_html(file_path))
                    
        if not all_chunks:
            return print("No source documents discovered.")

        print(f"Generating vectors for {len(all_chunks)} chunks...")
        texts = [chunk["text"] for chunk in all_chunks]
        dense_embeddings = self.embeddings_model.embed_documents(texts)
        
        points = []
        for idx, (chunk, dense_vector) in enumerate(zip(all_chunks, dense_embeddings)):
            points.append(
                models.PointStruct(
                    id=idx,
                    # We store both dense vectors and native BM25 text structures simultaneously
                    vector={
                        "dense": dense_vector,
                        "sparse": models.Document(text=chunk["text"], model="qdrant/bm25")
                    },
                    payload={"page_content": chunk["text"], **chunk["metadata"]}
                )
            )
            
        self.client.upsert(collection_name=self.retrieval_cfg["collection_name"], points=points)
        print("🎉 Success! Data ingested with Hybrid Dense+Sparse indexing rules.")

if __name__ == "__main__":
    DataIngestionPipeline().run_pipeline()