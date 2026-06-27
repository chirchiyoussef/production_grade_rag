import yaml
import numpy as np
from qdrant_client import QdrantClient
from langchain_ollama import OllamaEmbeddings
from flashrank import Ranker, RerankRequest
from qdrant_client.http import models

class AdvancedRetrievalSystem:
    def __init__(self, config_path: str = "config/config.yaml"):
        with open(config_path, "r") as f:
            self.config = yaml.safe_load(f)
            
        self.retrieval_cfg = self.config["retrieval"]
        self.embeddings_model = OllamaEmbeddings(model=self.retrieval_cfg['embedding_model'])
        self.client = QdrantClient(host=self.retrieval_cfg["host"], port=self.retrieval_cfg["port"])
        self.ranker = Ranker(model_name=self.retrieval_cfg["rerank_model"])



    def search(self, query: str, top_k: int = None) -> list[dict]:
        limit_k = top_k or self.retrieval_cfg["top_k"]
        pool_limit = self.retrieval_cfg["candidate_pool_limit"]
        query_dense = self.embeddings_model.embed_query(query)
        
        # 1. Hybrid Search using Qdrant Native RRF
        response = self.client.query_points(
            collection_name=self.retrieval_cfg["collection_name"],
            prefetch=[
                models.Prefetch(
                    query=models.Document(text=query, model="qdrant/bm25"),
                    using="sparse",
                    limit=pool_limit
                ),
                models.Prefetch(
                    query=query_dense,
                    using="dense",
                    limit=pool_limit
                )
            ],
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            limit=pool_limit
        )
        
        if not response.points:
            return []

        # 2. Extract context for FlashRank
        passages = [
            {
                "id": p.id, 
                "text": p.payload.get("page_content", ""),
                "meta": {
                    "source": p.payload.get("source", "Unknown"), 
                    "page": p.payload.get("page", 0)
                }
            } 
            for p in response.points
        ]
        
        # 3. Rerank
        rerank_results = self.ranker.rerank(RerankRequest(query=query, passages=passages))
        
        # 4. Format Output
        return [{
            "text": hit["text"],
            "source": hit["meta"]["source"],
            "page": hit["meta"]["page"],
            "score": hit["score"]
        } for hit in rerank_results[:limit_k]]