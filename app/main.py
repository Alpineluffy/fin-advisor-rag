# app/main.py
# ===========
# This is the entry point for the entire application.
# It creates the FastAPI app and connects all the routers.
#
# TO RUN:
#   uvicorn app.main:app --reload
#
# Then open: http://localhost:8000/docs for interactive API docs

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import documents, query

# Create the FastAPI application
app = FastAPI(
    title="AI Financial Advisor Assistant",
    description="""
    A GenAI tool that helps financial advisors answer client questions,
    summarize portfolios, and draft reports using secure RAG 
    (Retrieval-Augmented Generation) from financial documents.
    
    ## How It Works
    1. **Upload** client documents (PDF, CSV, TXT)
    2. **Ask questions** — the system retrieves relevant info and generates answers using Claude
    3. **Generate** summaries, risk notes, and client emails
    4. **Audit trail** — every action is logged for compliance
    """,
    version="1.0.0",
)

# ---- CORS Middleware ----
# This allows the React frontend (Phase 4) to make requests to this API.
# Without CORS, browsers block requests from different origins (ports/domains).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Register Routers ----
# Each router handles a group of related endpoints
app.include_router(documents.router)  # /documents/upload, /documents/, etc.
app.include_router(query.router)      # /query/ask, /query/summarize, etc.


# ---- Root Endpoint ----
@app.get("/")
def root():
    """Health check / welcome message."""
    return {
        "message": "AI Financial Advisor Assistant API",
        "status": "running",
        "docs": "Visit /docs for interactive API documentation",
        "endpoints": {
            "upload_document": "POST /documents/upload",
            "list_documents": "GET /documents/",
            "ask_question": "POST /query/ask",
            "generate_summary": "POST /query/summarize",
            "generate_risk_note": "POST /query/risk-note",
            "draft_email": "POST /query/draft-email",
        },
    }


@app.get("/health")
def health_check():
    """Simple health check for monitoring."""
    return {"status": "healthy"}
