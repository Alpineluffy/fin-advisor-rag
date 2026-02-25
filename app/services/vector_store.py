# app/services/vector_store.py
# =============================
# This service handles storing embeddings in PostgreSQL (via pgvector)
# and searching for similar text when an advisor asks a question.
#
# THE RAG SEARCH FLOW:
# 1. Advisor asks: "What's the risk level of John's portfolio?"
# 2. We embed the question → [0.12, -0.45, ...]
# 3. We search pgvector for chunks whose embeddings are closest to the question
# 4. We return the top-k most similar chunks
# 5. (Phase 2) We feed those chunks to Claude to generate an answer

from sqlalchemy.orm import Session
from sqlalchemy import text
from app.models import Document, DocumentChunk, AuditLog
from app.services.embedding_service import EmbeddingService
from app.services.document_processor import DocumentProcessor
import json


class VectorStore:
    """Manages storing and searching document embeddings in pgvector."""

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.document_processor = DocumentProcessor()

    def ingest_document(
        self,
        db: Session,
        file_path: str,
        filename: str,
        file_type: str,
        client_name: str = None,
        description: str = None,
    ) -> Document:
        """
        Full ingestion pipeline: parse file → chunk → embed → store.

        This is the main method called when a user uploads a document.

        Args:
            db: Database session
            file_path: Path to the uploaded file
            filename: Original filename
            file_type: File extension (pdf, csv, txt)
            client_name: Which client this belongs to
            description: Optional notes

        Returns:
            The created Document object with all its chunks
        """
        # Step 1: Create the document record
        document = Document(
            filename=filename,
            file_type=file_type,
            client_name=client_name,
            description=description,
        )
        db.add(document)
        db.flush()  # Assigns an ID without committing the transaction

        # Step 2: Extract text and split into chunks
        print(f"Processing {filename}...")
        chunks_data = self.document_processor.process_file(file_path)
        print(f"Created {len(chunks_data)} chunks")

        if not chunks_data:
            raise ValueError(f"No text could be extracted from {filename}")

        # Step 3: Generate embeddings for all chunks at once (batched = fast)
        print("Generating embeddings...")
        texts = [chunk["content"] for chunk in chunks_data]
        embeddings = self.embedding_service.embed_batch(texts)

        # Step 4: Store each chunk with its embedding in the database
        for i, (chunk_data, embedding) in enumerate(zip(chunks_data, embeddings)):
            chunk = DocumentChunk(
                document_id=document.id,
                chunk_index=i,
                content=chunk_data["content"],
                embedding=embedding,
                metadata_=chunk_data.get("metadata", {}),
            )
            db.add(chunk)

        # Step 5: Log the ingestion for audit
        audit_log = AuditLog(
            action="document_upload",
            details={
                "document_id": document.id,
                "filename": filename,
                "client_name": client_name,
                "num_chunks": len(chunks_data),
            },
        )
        db.add(audit_log)

        # Commit everything in one transaction
        db.commit()
        db.refresh(document)

        print(f"Successfully ingested {filename}: {len(chunks_data)} chunks stored")
        return document

    def similarity_search(
        self,
        db: Session,
        query: str,
        top_k: int = 5,
        client_name: str = None,
    ) -> list[dict]:
        """
        Find the most relevant document chunks for a given question.
        """
        # Step 1: Convert the question to an embedding
        query_embedding = self.embedding_service.embed_text(query)
        embedding_str = "[" + ",".join(str(x) for x in query_embedding) + "]"

        # Step 2: Search pgvector using cosine similarity
        if client_name:
            sql = text(
                "SELECT dc.id, dc.content, dc.chunk_index, dc.metadata, "
                "d.filename, d.client_name, "
                "1 - (dc.embedding <=> cast(:query_embedding as vector)) AS similarity "
                "FROM document_chunks dc "
                "JOIN documents d ON dc.document_id = d.id "
                "WHERE d.client_name = :client_name "
                "ORDER BY dc.embedding <=> cast(:query_embedding as vector) "
                "LIMIT :top_k"
            )
            results = db.execute(
                sql,
                {"query_embedding": embedding_str, "client_name": client_name, "top_k": top_k},
            ).fetchall()
        else:
            sql = text(
                "SELECT dc.id, dc.content, dc.chunk_index, dc.metadata, "
                "d.filename, d.client_name, "
                "1 - (dc.embedding <=> cast(:query_embedding as vector)) AS similarity "
                "FROM document_chunks dc "
                "JOIN documents d ON dc.document_id = d.id "
                "ORDER BY dc.embedding <=> cast(:query_embedding as vector) "
                "LIMIT :top_k"
            )
            results = db.execute(
                sql,
                {"query_embedding": embedding_str, "top_k": top_k},
            ).fetchall()

        # Step 3: Format results
        formatted = []
        for row in results:
            formatted.append({
                "chunk_id": row.id,
                "content": row.content,
                "chunk_index": row.chunk_index,
                "document_filename": row.filename,
                "client_name": row.client_name,
                "similarity_score": round(float(row.similarity), 4),
                "metadata": row.metadata or {},
            })

        return formatted
