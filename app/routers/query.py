# app/routers/query.py
# ====================
# API endpoint for asking questions (the core RAG experience).
#
# THIS IS WHERE THE MAGIC HAPPENS:
# 1. Advisor types a question
# 2. We search our vector database for relevant document chunks
# 3. We send those chunks + the question to Claude
# 4. Claude generates a grounded answer with citations
# 5. We log everything for audit compliance

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AuditLog
from app.schemas import QueryRequest, QueryResponse, SourceChunk
from app.services.vector_store import VectorStore
from app.services.llm_service import LLMService

router = APIRouter(prefix="/query", tags=["Query & RAG"])

# Initialize services
vector_store = VectorStore()
llm_service = LLMService()


@router.post("/ask", response_model=QueryResponse)
def ask_question(
    request: QueryRequest,
    db: Session = Depends(get_db),
):
    """
    Ask a question about client documents using RAG.

    The full pipeline:
    1. Your question → embedded into a vector
    2. Vector search finds the most relevant document chunks
    3. Claude reads those chunks and generates an answer
    4. Everything is logged for audit compliance

    Example questions:
    - "What is the current asset allocation for John Smith?"
    - "Summarize the risk factors in the latest portfolio report"
    - "What were the top-performing holdings last quarter?"
    """
    # Step 1: Retrieve relevant chunks from the vector database
    retrieved_chunks = vector_store.similarity_search(
        db=db,
        query=request.question,
        top_k=request.top_k,
        client_name=request.client_name,
    )

    if not retrieved_chunks:
        raise HTTPException(
            status_code=404,
            detail="No relevant documents found. Please upload documents first.",
        )

    # Step 2: Generate answer using Gemini with the retrieved context
    try:
        answer = llm_service.generate_answer(
            question=request.question,
            context_chunks=retrieved_chunks,
            task_type="qa",
        )
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    # Step 3: Format source citations
    sources = [
        SourceChunk(
            content=chunk["content"][:200] + "..." if len(chunk["content"]) > 200 else chunk["content"],
            document_filename=chunk["document_filename"],
            chunk_index=chunk["chunk_index"],
            similarity_score=chunk["similarity_score"],
        )
        for chunk in retrieved_chunks
    ]

    # Step 4: Log for audit
    audit_log = AuditLog(
        action="rag_query",
        details={
            "question": request.question,
            "client_name": request.client_name,
            "num_chunks_retrieved": len(retrieved_chunks),
            "top_similarity_score": retrieved_chunks[0]["similarity_score"] if retrieved_chunks else 0,
            "answer_preview": answer[:200],
            "model": llm_service.model_name,
        },
    )
    db.add(audit_log)
    db.commit()

    return QueryResponse(
        answer=answer,
        sources=sources,
        model_used=llm_service.model_name,
    )


@router.post("/summarize")
def generate_summary(
    request: QueryRequest,
    db: Session = Depends(get_db),
):
    """Generate a portfolio summary based on client documents."""
    retrieved_chunks = vector_store.similarity_search(
        db=db,
        query=request.question,
        top_k=request.top_k,
        client_name=request.client_name,
    )

    if not retrieved_chunks:
        raise HTTPException(status_code=404, detail="No relevant documents found.")

    try:
        answer = llm_service.generate_answer(
            question=request.question,
            context_chunks=retrieved_chunks,
            task_type="summary",
        )
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    # Audit log
    db.add(AuditLog(action="summary_generation", details={"question": request.question, "client": request.client_name}))
    db.commit()

    return {"summary": answer, "sources_used": len(retrieved_chunks)}


@router.post("/risk-note")
def generate_risk_note(
    request: QueryRequest,
    db: Session = Depends(get_db),
):
    """Generate a risk assessment note based on client documents."""
    retrieved_chunks = vector_store.similarity_search(
        db=db,
        query=request.question,
        top_k=request.top_k,
        client_name=request.client_name,
    )

    if not retrieved_chunks:
        raise HTTPException(status_code=404, detail="No relevant documents found.")

    try:
        answer = llm_service.generate_answer(
            question=request.question,
            context_chunks=retrieved_chunks,
            task_type="risk_note",
        )
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    db.add(AuditLog(action="risk_note_generation", details={"question": request.question, "client": request.client_name}))
    db.commit()

    return {"risk_note": answer, "sources_used": len(retrieved_chunks)}


@router.post("/draft-email")
def draft_client_email(
    request: QueryRequest,
    db: Session = Depends(get_db),
):
    """Draft a client email based on portfolio documents."""
    retrieved_chunks = vector_store.similarity_search(
        db=db,
        query=request.question,
        top_k=request.top_k,
        client_name=request.client_name,
    )

    if not retrieved_chunks:
        raise HTTPException(status_code=404, detail="No relevant documents found.")

    try:
        answer = llm_service.generate_answer(
            question=request.question,
            context_chunks=retrieved_chunks,
            task_type="client_email",
        )
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e))

    db.add(AuditLog(action="email_draft", details={"question": request.question, "client": request.client_name}))
    db.commit()

    return {"email_draft": answer, "sources_used": len(retrieved_chunks)}
