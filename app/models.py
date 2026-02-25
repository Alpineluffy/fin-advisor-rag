# app/models.py
# =============
# These are SQLAlchemy "models" — Python classes that map directly to database tables.
# Each class = one table. Each attribute = one column.
#
# When you do: Document(filename="report.pdf", file_type="pdf")
# SQLAlchemy translates that to: INSERT INTO documents (filename, file_type) VALUES ('report.pdf', 'pdf')

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector  # Special column type for embeddings
from datetime import datetime

from app.database import Base


class Document(Base):
    """
    Represents an uploaded file (PDF, CSV, etc.)
    One document can have many chunks (one-to-many relationship).
    """
    __tablename__ = "documents"  # Must match the table name in init.sql

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    client_name = Column(String(255))
    description = Column(Text)

    # Relationship: doc.chunks gives you all chunks for this document
    # "cascade='all, delete-orphan'" means: if you delete a document, delete its chunks too
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Document(id={self.id}, filename='{self.filename}')>"


class DocumentChunk(Base):
    """
    A small piece of text from a document, with its vector embedding.
    This is the core of RAG — when an advisor asks a question, we search
    these chunks to find the most relevant text.
    """
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    chunk_index = Column(Integer, nullable=False)   # Position in the document (0, 1, 2...)
    content = Column(Text, nullable=False)           # The actual text
    embedding = Column(Vector(384))                  # 384-dim vector from all-MiniLM-L6-v2
    metadata_ = Column("metadata", JSON, default={}) # Extra info (page number, etc.)

    # Relationship: chunk.document gives you the parent document
    document = relationship("Document", back_populates="chunks")

    def __repr__(self):
        return f"<DocumentChunk(id={self.id}, doc={self.document_id}, index={self.chunk_index})>"


class AuditLog(Base):
    """
    Tracks every action in the system for compliance.
    In finance, you need to show regulators exactly what the AI did and why.
    """
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(100), nullable=False)  # e.g., 'document_upload', 'query', 'generation'
    details = Column(JSON, default={})             # Flexible payload
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<AuditLog(id={self.id}, action='{self.action}')>"
