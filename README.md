AI Financial Advisor Assistant with Secure RAG
Overview
A Retrieval-Augmented Generation (RAG) system designed to assist financial advisors in securely analyzing client documents and generating AI-powered insights.
This application allows advisors to:
Upload financial documents (PDFs, CSVs)
Ask portfolio-related questions
Receive AI-generated summaries, risk notes, and client-ready email drafts
View source citations for transparency
Log prompts and responses for audit tracking
The system combines document retrieval with LLM generation to ensure responses are grounded in actual client data.
Architecture Summary
The system follows a secure RAG pipeline:
Document Upload
→ Text Extraction & Chunking
→ Embedding Generation (Local)
→ Storage in PostgreSQL + pgvector
→ Similarity Search (Top-K Retrieval)
→ Context Injection into LLM
→ Response Generation (Claude API)
→ Audit Logging
This ensures model outputs are based on retrieved document context rather than ungrounded generation.
Tech Stack
Backend
Python 3.11+
FastAPI (REST API framework)
LangChain (document processing & orchestration)
PostgreSQL + pgvector (vector similarity search)
SQLAlchemy (ORM layer)
Pydantic (schema validation)
LLM Layer
Anthropic Claude API
Retrieval-Augmented Generation (RAG)
Embeddings
sentence-transformers (runs locally, no API dependency)
Infrastructure
Docker (PostgreSQL + pgvector container)
Environment-based configuration
AWS-ready architecture (planned Phase 5)
Frontend
React (Phase 4)
Core Features (Phase 1)
1. Document Ingestion
Upload PDF or CSV documents
Extract and normalize text
Intelligent chunking for retrieval
Store document metadata in database
2. Vector Embedding & Storage
Generate embeddings locally using sentence-transformers
Store vectors in PostgreSQL with pgvector extension
Indexed similarity search
3. Context-Aware Question Answering
Accept advisor query
Retrieve top-K most relevant document chunks
Inject retrieved context into Claude prompt
Generate grounded response
Include source references
4. Audit Logging
Store prompt text
Store model response
Track timestamp and metadata
Enable compliance review
Phase 1: Setup Instructions
Prerequisites
Python 3.11+
Docker Desktop
Anthropic API Key (Claude)
Step-by-Step Setup
# 1. Navigate to project directory
cd fin-advisor-rag

# 2. Start PostgreSQL + pgvector
docker-compose up -d

# 3. Create virtual environment
python -m venv venv

# Mac/Linux:
source venv/bin/activate

# Windows:
# venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Configure environment variables
cp .env.example .env
# Add your ANTHROPIC_API_KEY inside .env

# 6. Run backend
uvicorn app.main:app --reload

# 7. Open interactive docs
# http://localhost:8000/docs
Project Structure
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
API Endpoints (Phase 1)
POST /upload
Uploads a document and stores its embeddings.
POST /query
Accepts advisor question and returns AI-generated answer with citations.
GET /health
Basic health check endpoint.
Security & Design Considerations
Embeddings generated locally (no external embedding API calls)
Retrieval-first generation to reduce hallucinations
Structured prompt construction
Environment-based secret management
Input validation via Pydantic
Dockerized database environment
Audit logging of prompts and outputs
Planned Phases
Phase 2
Improved citation formatting
Enhanced risk summary templates
Performance optimization of vector search
Phase 3
Guardrails and output validation
Prompt templating refinement
Response streaming
Phase 4
React frontend
Advisor dashboard
Document management UI
Phase 5
Dockerized full-stack deployment
AWS hosting (EC2 + RDS)
Production configuration
Why This Project Matters
This project demonstrates:
End-to-end RAG system implementation
Vector database integration with pgvector
Secure LLM integration
Full-stack API design with FastAPI
Financial-domain AI workflow modeling
Audit-aware GenAI system architecture
It reflects practical enterprise AI system design for financial advisory use cases.
Author
Snehith Reddy
MS Computer Science
Full-Stack & AI Engineer
