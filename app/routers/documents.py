# app/routers/documents.py
# ========================
# API endpoints for document management (upload, list, delete).
#
# WHAT'S A "ROUTER"?
# FastAPI lets you organize endpoints into separate files called "routers".
# This keeps your code clean — all document-related endpoints live here.

import os
import shutil
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models import Document, DocumentChunk
from app.schemas import DocumentUploadResponse, DocumentListItem
from app.services.vector_store import VectorStore
from app.config import get_settings

settings = get_settings()

# Create the router — all endpoints here will be prefixed with "/documents"
router = APIRouter(prefix="/documents", tags=["Documents"])

# Create a single VectorStore instance (reused across requests)
vector_store = VectorStore()


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(..., description="PDF, CSV, or TXT file to upload"),
    client_name: Optional[str] = Form(None, description="Client this document belongs to"),
    description: Optional[str] = Form(None, description="Optional description"),
    db: Session = Depends(get_db),
):
    """
    Upload a document, process it, and store embeddings.

    This is the main ingestion endpoint. When you upload a PDF:
    1. File is saved to disk temporarily
    2. Text is extracted and split into chunks
    3. Each chunk gets an embedding (vector representation)
    4. Chunks + embeddings are stored in PostgreSQL/pgvector
    5. The file is cleaned up

    Try it out: Go to http://localhost:8000/docs and use this endpoint!
    """
    # Validate file type
    filename = file.filename
    file_ext = os.path.splitext(filename)[1].lower()
    allowed_types = {".pdf", ".csv", ".txt"}

    if file_ext not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file_ext}. Allowed: {', '.join(allowed_types)}",
        )

    # Validate file size
    # We read the content to check size (UploadFile doesn't give size upfront)
    contents = await file.read()
    max_bytes = settings.max_file_size_mb * 1024 * 1024
    if len(contents) > max_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {settings.max_file_size_mb}MB",
        )

    # Save file to disk temporarily
    os.makedirs(settings.upload_dir, exist_ok=True)
    file_path = os.path.join(settings.upload_dir, filename)

    try:
        with open(file_path, "wb") as f:
            f.write(contents)

        # Process the document (parse → chunk → embed → store)
        document = vector_store.ingest_document(
            db=db,
            file_path=file_path,
            filename=filename,
            file_type=file_ext.lstrip("."),
            client_name=client_name,
            description=description,
        )

        # Count chunks for the response
        num_chunks = db.query(DocumentChunk).filter(
            DocumentChunk.document_id == document.id
        ).count()

        return DocumentUploadResponse(
            id=document.id,
            filename=document.filename,
            file_type=document.file_type,
            client_name=document.client_name,
            num_chunks=num_chunks,
            message=f"Successfully processed '{filename}' into {num_chunks} searchable chunks.",
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")

    finally:
        # Clean up the temp file
        if os.path.exists(file_path):
            os.remove(file_path)


@router.get("/", response_model=list[DocumentListItem])
def list_documents(
    client_name: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """
    List all uploaded documents, optionally filtered by client name.
    """
    query = db.query(Document)

    if client_name:
        query = query.filter(Document.client_name == client_name)

    documents = query.order_by(Document.uploaded_at.desc()).all()

    results = []
    for doc in documents:
        num_chunks = db.query(DocumentChunk).filter(
            DocumentChunk.document_id == doc.id
        ).count()
        results.append(
            DocumentListItem(
                id=doc.id,
                filename=doc.filename,
                file_type=doc.file_type,
                client_name=doc.client_name,
                description=doc.description,
                uploaded_at=doc.uploaded_at,
                num_chunks=num_chunks,
            )
        )

    return results


@router.delete("/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    """
    Delete a document and all its chunks.
    The CASCADE in our database schema handles deleting chunks automatically.
    """
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    filename = document.filename
    db.delete(document)
    db.commit()

    return {"message": f"Document '{filename}' and all its chunks have been deleted."}
