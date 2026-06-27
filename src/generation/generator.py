import yaml
import ollama
from src.retrieval.retrieve import AdvancedRetrievalSystem

class RAGGenerationEngine:
    def __init__(self, config_path: str = "config/config.yaml"):
        with open(config_path, "r") as f:
            self.config = yaml.safe_load(f)
            
        self.gen_cfg = self.config["generation"]
        self.retriever = AdvancedRetrievalSystem(config_path=config_path)

    def build_prompt(self, query: str, context_chunks: list[dict]) -> str:
        context_str = ""
        for i, chunk in enumerate(context_chunks, start=1):
            # Fixed the citation logic to match your desired format
            context_str += f"[Document {i}]\nSource: {chunk['source']} | Page: {chunk['page']}\nContent: {chunk['text']}\n{'-'*40}\n"

        return f"""You are a professional legal AI assistant. Answer using ONLY the provided text context. 

RULES:
1. If the context does not contain the answer, say: "I cannot find the answer."
2. Cite sources using [Document X].
3. Be professional and objective.

---
CONTEXT:
{context_str}
---

USER QUESTION: {query}
"""

    def answer_question(self, query: str) -> str:
        # 1. Retrieve
        context_chunks = self.retriever.search(query=query)
        
        # 2. Build Prompt
        full_prompt = self.build_prompt(query, context_chunks)
        
        # 3. Generate (Stream=False to return a full string to the API)
        response = ollama.generate(
            model=self.gen_cfg["llm_model"],
            prompt=full_prompt,
            options={"temperature": self.gen_cfg["temperature"]}
        )
        
        # 4. Return the response string
        return response['response']

# The if __name__ == "__main__" block remains, 
# but now answer_question returns the data instead of printing it.