# AI Financial Advisor Assistant with Secure RAG

## 🚀 Overview

A Retrieval-Augmented Generation (RAG) system designed to assist financial advisors in securely analyzing client documents and generating grounded AI insights.

This application enables advisors to:

- Upload financial documents (PDFs, CSVs)
- Ask portfolio-related questions
- Receive AI-generated summaries, risk notes, and client-ready email drafts
- View source citations for transparency
- Log prompts and responses for audit tracking

The system combines vector-based document retrieval with LLM generation to ensure responses are grounded in actual client data.

---

## 🏗️ Architecture

### RAG Pipeline Flow

Document Upload  
→ Text Extraction & Chunking  
→ Embedding Generation (Local)  
→ PostgreSQL + pgvector  
→ Similarity Search (Top-K Retrieval)  
→ Context Injection into LLM  
→ Response Generation (Claude API)  
→ Audit Logging  

This ensures responses are based on retrieved document context rather than ungrounded generation.

---

## 🛠️ Tech Stack

### Backend
- Python 3.11+
- FastAPI
- LangChain
- PostgreSQL + pgvector
- SQLAlchemy
- Pydantic

### LLM Layer
- Anthropic Claude API
- Retrieval-Augmented Generation (RAG)

### Embeddings
- sentence-transformers (runs locally)

### Infrastructure
- Docker (PostgreSQL + pgvector)
- Environment-based configuration
- AWS-ready architecture (planned Phase 5)

### Frontend
- React (Phase 4)

---

## 📌 Core Features (Phase 1)

### 1️⃣ Document Ingestion
- Upload PDF or CSV documents
- Extract and normalize text
- Intelligent chunking for retrieval
- Store document metadata in database

### 2️⃣ Vector Embedding & Storage
- Generate embeddings locally using sentence-transformers
- Store vectors in PostgreSQL with pgvector
- Indexed similarity search

### 3️⃣ Context-Aware Question Answering
- Accept advisor query
- Retrieve top-K relevant document chunks
- Inject retrieved context into Claude prompt
- Generate grounded response
- Include source references

### 4️⃣ Audit Logging
- Store prompt text
- Store model response
- Track timestamp and metadata
- Enable compliance review

---

## ⚙️ Setup Instructions

### Prerequisites

- Python 3.11+
- Docker Desktop
- Anthropic API Key (Claude)

### Installation

```bash
cd fin-advisor-rag

# Start PostgreSQL + pgvector
docker-compose up -d

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Mac/Linux
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Add your ANTHROPIC_API_KEY in .env

# Run backend
uvicorn app.main:app --reload
```

Open in browser:

http://localhost:8000/docs

---

## 📂 Project Structure

```text
fin-advisor-rag/
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── services/
│   │   ├── document_processor.py
│   │   ├── embedding_service.py
│   │   └── vector_store.py
│   └── routers/
```

---

## 🔌 API Endpoints

### POST `/upload`
Upload and index financial document.

### POST `/query`
Submit portfolio-related question and receive grounded AI response.

### GET `/health`
Service health check.

---

## 🔐 Design Considerations

- Retrieval-first generation to reduce hallucinations
- Local embeddings for cost efficiency
- Schema validation via Pydantic
- Dockerized database environment
- Prompt & response logging for auditability

---

## 🗺️ Roadmap

### Phase 2
- Improved citation formatting
- Enhanced financial summary templates

### Phase 3
- Guardrails & structured outputs
- Response streaming

### Phase 4
- React dashboard for advisors

### Phase 5
- Full AWS deployment

---

## 👨‍💻 Author

Snehith Reddy  
MS Computer Science  
Full-Stack & AI Engineer
