-- init.sql
-- ========
-- This file runs ONCE when the Postgres container is first created.
-- It sets up the pgvector extension and creates our tables.

-- Enable the pgvector extension (lets us store/search vector embeddings)
CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================================
-- TABLE: documents
-- Stores metadata about each uploaded file (PDF, CSV, etc.)
-- ============================================================
CREATE TABLE IF NOT EXISTS documents (
    id SERIAL PRIMARY KEY,                          -- Auto-incrementing unique ID
    filename VARCHAR(500) NOT NULL,                 -- Original filename
    file_type VARCHAR(50) NOT NULL,                 -- 'pdf', 'csv', etc.
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- When it was uploaded
    client_name VARCHAR(255),                       -- Which client this belongs to
    description TEXT                                -- Optional notes about the document
);

-- ============================================================
-- TABLE: document_chunks
-- Each document is split into small "chunks" of text.
-- Each chunk gets an embedding (a vector of numbers) that
-- represents its meaning. This is what makes RAG search work.
-- ============================================================
CREATE TABLE IF NOT EXISTS document_chunks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER REFERENCES documents(id) ON DELETE CASCADE,  -- Links to parent document
    chunk_index INTEGER NOT NULL,               -- Order of this chunk in the document (0, 1, 2...)
    content TEXT NOT NULL,                      -- The actual text of this chunk
    embedding vector(384),                     -- 384-dimensional vector (from all-MiniLM-L6-v2 model)
    metadata JSONB DEFAULT '{}'::jsonb         -- Flexible extra data (page number, section, etc.)
);

-- ============================================================
-- INDEX: Speeds up similarity searches on embeddings
-- Uses cosine distance — measures how "similar" two vectors are
-- ============================================================
CREATE INDEX IF NOT EXISTS idx_chunks_embedding
    ON document_chunks
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);

-- ============================================================
-- TABLE: audit_logs
-- Tracks every action for compliance (important in finance!)
-- ============================================================
CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    action VARCHAR(100) NOT NULL,               -- e.g., 'document_upload', 'query', 'generation'
    details JSONB DEFAULT '{}'::jsonb,          -- Flexible payload (prompt, response, sources, etc.)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
