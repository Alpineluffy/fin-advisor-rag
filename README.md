# AI Financial Advisor Assistant with Secure RAG

## What This Project Does
A GenAI tool that helps financial advisors:
- Upload client documents (PDFs, CSVs)
- Ask questions about client portfolios
- Get AI-generated summaries, risk notes, and client emails
- All with audit logging and source citations

## Tech Stack
- **Backend**: Python + FastAPI
- **LLM**: Anthropic Claude API
- **Vector DB**: PostgreSQL + pgvector
- **Embeddings**: sentence-transformers (free, runs locally)
- **Document Processing**: LangChain
- **Frontend**: React (Phase 4)
- **Deployment**: Docker + AWS (Phase 5)

---

## Phase 1: Setup Instructions

### Prerequisites
1. **Python 3.11+** — Download from https://python.org
2. **Docker Desktop** — Download from https://docker.com
3. **Anthropic API Key** — Get one at https://console.anthropic.com

### Step-by-Step Setup

```bash
# 1. Clone or copy this project folder
cd fin-advisor-rag

# 2. Start PostgreSQL + pgvector with Docker
docker-compose up -d

# 3. Create a Python virtual environment
python -m venv venv

# On Mac/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Copy the example env file and add your API key
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# 6. Run the app
uvicorn app.main:app --reload

# 7. Open your browser to:
# http://localhost:8000/docs  (interactive API docs)
```

---

## Project Structure (Phase 1)
```
fin-advisor-rag/
├── docker-compose.yml      # Runs Postgres + pgvector
├── requirements.txt        # Python dependencies
├── .env.example            # Template for secrets
├── app/
│   ├── main.py             # FastAPI app entry point
│   ├── config.py           # Settings & environment variables
│   ├── database.py         # Database connection
│   ├── models.py           # Database table definitions
│   ├── schemas.py          # Request/Response data shapes
│   ├── services/
│   │   ├── document_processor.py  # PDF/CSV parsing + chunking
│   │   ├── embedding_service.py   # Text → vector embeddings
│   │   └── vector_store.py        # Store/search vectors in pgvector
│   └── routers/
│       └── documents.py    # API endpoints for document upload
```
