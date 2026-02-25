# app/schemas.py
# ==============
# Pydantic "schemas" define the shape of data going in and out of the API.
#
# WHY DO WE NEED THESE + MODELS?
# - models.py = database tables (how data is stored)
# - schemas.py = API contracts (how data is sent/received over HTTP)
#
# Example: The database stores an auto-generated 'id' and 'uploaded_at',
# but when uploading a file, the user only sends 'client_name' and 'description'.
# Schemas let us define exactly what each endpoint expects and returns.

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


# ===========================
# Document Schemas
# ===========================

class DocumentUploadResponse(BaseModel):
    """What the API returns after a successful document upload."""
    id: int
    filename: str
    file_type: str
    client_name: Optional[str] = None
    num_chunks: int = Field(description="How many text chunks were created from this document")
    message: str

    class Config:
        from_attributes = True  # Allows creating from SQLAlchemy model objects


class DocumentListItem(BaseModel):
    """Summary of a document (used when listing all documents)."""
    id: int
    filename: str
    file_type: str
    client_name: Optional[str] = None
    description: Optional[str] = None
    uploaded_at: datetime
    num_chunks: int = 0

    class Config:
        from_attributes = True


# ===========================
# Query Schemas (Phase 2 preview)
# ===========================

class QueryRequest(BaseModel):
    """What an advisor sends when asking a question."""
    question: str = Field(min_length=3, description="The advisor's question")
    client_name: Optional[str] = Field(None, description="Filter to a specific client's documents")
    top_k: int = Field(5, ge=1, le=20, description="Number of relevant chunks to retrieve")


class SourceChunk(BaseModel):
    """A chunk of text retrieved as evidence for an answer."""
    content: str
    document_filename: str
    chunk_index: int
    similarity_score: float


class QueryResponse(BaseModel):
    """What the API returns in response to an advisor's question."""
    answer: str
    sources: list[SourceChunk] = []
    model_used: str = "gemini-2.0-flash"


# ===========================
# Audit Log Schemas
# ===========================

class AuditLogResponse(BaseModel):
    """An audit log entry."""
    id: int
    action: str
    details: dict
    created_at: datetime

    class Config:
        from_attributes = True
