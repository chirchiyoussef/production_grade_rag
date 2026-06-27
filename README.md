# 🧠 Production-Grade RAG System
 
> A modular, production-ready **Retrieval-Augmented Generation (RAG)** system engineered for high-precision domain-specific knowledge retrieval.
 
This project goes beyond basic chatbot implementations by focusing on **hybrid retrieval**, **multi-stage reranking**, and **deterministic generation** — all fully containerized for professional deployment and reproducibility.
 
---
 
## 🚀 Project Overview
 
End-to-end pipeline to ingest, index, and query documents with industry-standard practices:
 
| Component | Description |
|---|---|
| **Ingestion** | Robust document parsing (PDF, HTML, TXT) with smart chunking |
| **Hybrid Search** | Combines semantic (dense) and keyword (sparse) retrieval |
| **Precision Reranking** | Filters and optimizes context to reduce hallucinations |
| **Deployment** | Fully orchestrated with Docker for consistent environments |
 
---
 
## 🏗️ System Architecture
 
The system follows a **3-tier decoupled design**:
 
### Layer 1 — Data (Qdrant)
- Stores dense embeddings and sparse BM25 representations
- Optimized for high-speed hybrid retrieval
### Layer 2 — Backend (FastAPI)
- Manages ingestion pipeline, retrieval orchestration, and reranking
- Exposes REST API: `POST /ask`
### Layer 3 — Frontend (React + Vite)
- Modern UI built with Tailwind CSS
- Located in `/frontend`
- Communicates with backend via REST API
---
 
## 🔍 Key Engineering Techniques
 
### 🔹 Hybrid Retrieval (BM25 + Dense Embeddings)
- **Embeddings:** `nomic-embed-text`
- **Sparse retrieval:** BM25
- **Fusion:** Reciprocal Rank Fusion (RRF)
### 🔹 Two-Stage Precision Reranking
- **Framework:** FlashRank with cross-encoder
- **Model:** `ms-marco-TinyBERT-L-2-v2`
- Filters irrelevant results before LLM generation
### 🔹 Deterministic Generation
- **LLM:** `qwen2.5:7b` via Ollama
- **Temperature:** `0.0`
- Ensures consistent and reproducible outputs
### 🔹 Config-Driven Design
- All parameters controlled via `config/config.yaml`
- Allows tuning of chunk size & overlap, retrieval top-k, reranking parameters, and model selection
### 🔹 Decoupled Deployment
- Backend, database, and frontend containerized via Docker Compose
- Enables reproducibility, scalability, and environment consistency
---
 
## 🛠️ Tech Stack
 
| Layer | Technology |
|---|---|
| Backend | FastAPI (Python) |
| Frontend | React, Vite, Tailwind CSS |
| Database | Qdrant |
| LLM | Ollama (`qwen2.5:7b`) |
| Embeddings | `nomic-embed-text` |
| Reranking | FlashRank (`ms-marco-TinyBERT-L-2-v2`) |
| Deployment | Docker & Docker Compose |
 
---
 
## 📁 Project Structure
 
```
.
├── config/
│
├── data/
│
├── src/
│   ├── ingestion/
│   ├── retrieval/
│   ├── generation/
│   └── api/
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── package-lock.json
│
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .gitignore
└── README.md
```
 
---
 
## 🛠️ Prerequisites
 
- **Docker & Docker Compose**
- **Ollama** installed locally
Pull the required models:
 
```bash
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
```
 
---
 
## ⚡ Quick Start
 
**1. Launch infrastructure**
 
```bash
docker-compose up --build
```
 
**2. Run data ingestion**
 
```bash
docker-compose run --rm backend python -m src.ingestion.ingest
```
 
---
 
## 🎯 Resume-Ready Description
 
> Designed and implemented a production-grade RAG pipeline featuring a hybrid retrieval engine (BM25 + dense embeddings) and a cross-encoder reranking layer. Developed a modular, configuration-driven backend using FastAPI and Docker to ensure system reproducibility, low-latency document precision, and deterministic LLM generation.
