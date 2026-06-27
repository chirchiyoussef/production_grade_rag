# src/api/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from src.generation.generator import RAGGenerationEngine

# 1. Initialize the app
app = FastAPI(title="Production RAG API")

# 2. Add CORS so your React frontend can talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Initialize your engine ONCE when the server starts
engine = RAGGenerationEngine()

# 4. Define the request structure
class ChatRequest(BaseModel):
    query: str

# 5. The Endpoint
@app.post("/chat")
async def chat(request: ChatRequest):
    # This calls the exact logic you already tested
    response = engine.answer_question(request.query)
    return {"response": response}