# app/services/document_processor.py
# ===================================
# This service handles the first step of RAG:
# taking a raw document → extracting text → splitting into small chunks.
#
# WHY CHUNK TEXT?
# LLMs have limited context windows, and vector search works better on
# small, focused pieces of text. Instead of searching an entire 50-page PDF,
# we split it into ~500-character chunks and search those.
#
# FLOW:
# Upload PDF → Extract text from each page → Split into overlapping chunks
#              ↓
#         Return list of text chunks ready for embedding

import os
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from app.config import get_settings
import csv
import io

settings = get_settings()


class DocumentProcessor:
    """Extracts text from documents and splits it into chunks."""

    def __init__(self):
        # RecursiveCharacterTextSplitter is the most reliable splitter.
        # It tries to split on paragraphs first, then sentences, then words.
        # This keeps chunks meaningful rather than cutting mid-sentence.
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,       # Max characters per chunk
            chunk_overlap=settings.chunk_overlap,  # Overlap prevents losing context at boundaries
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],  # Try these split points in order
        )

    def process_pdf(self, file_path: str) -> list[dict]:
        """
        Extract text from a PDF and split it into chunks.

        Args:
            file_path: Path to the PDF file on disk

        Returns:
            List of dicts, each with 'content' and 'metadata' keys
            Example: [
                {"content": "Client portfolio shows...", "metadata": {"page": 1, "source": "report.pdf"}},
                {"content": "Risk assessment indicates...", "metadata": {"page": 1, "source": "report.pdf"}},
            ]
        """
        # PyPDFLoader reads each page of the PDF as a separate "document"
        loader = PyPDFLoader(file_path)
        pages = loader.load()  # List of Document objects (one per page)

        # Split all pages into chunks
        chunks = self.text_splitter.split_documents(pages)

        # Convert to our standard format
        results = []
        for i, chunk in enumerate(chunks):
            results.append({
                "content": chunk.page_content.strip(),
                "metadata": {
                    "page": chunk.metadata.get("page", 0),
                    "source": os.path.basename(file_path),
                    "chunk_index": i,
                },
            })

        return results

    def process_csv(self, file_path: str) -> list[dict]:
        """
        Process a CSV file into chunks.
        Each row becomes a text chunk with headers as context.

        Why? Financial data often comes in CSVs (transactions, holdings, etc.)
        Converting rows to natural language makes them searchable.
        """
        results = []

        with open(file_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows_text = []

            for row in reader:
                # Convert each row to a readable string
                # {"ticker": "AAPL", "shares": "100"} → "ticker: AAPL, shares: 100"
                row_text = ", ".join(f"{key}: {value}" for key, value in row.items() if value)
                rows_text.append(row_text)

            # Join all rows and split into chunks
            full_text = "\n".join(rows_text)
            chunks = self.text_splitter.split_text(full_text)

            for i, chunk in enumerate(chunks):
                results.append({
                    "content": chunk.strip(),
                    "metadata": {
                        "source": os.path.basename(file_path),
                        "chunk_index": i,
                        "type": "csv_data",
                    },
                })

        return results

    def process_text(self, text: str, source_name: str = "manual_input") -> list[dict]:
        """
        Process raw text input (for testing or manual entry).
        """
        chunks = self.text_splitter.split_text(text)
        return [
            {
                "content": chunk.strip(),
                "metadata": {"source": source_name, "chunk_index": i},
            }
            for i, chunk in enumerate(chunks)
        ]

    def process_file(self, file_path: str) -> list[dict]:
        """
        Auto-detect file type and process accordingly.
        This is the main method you'll call.
        """
        extension = Path(file_path).suffix.lower()

        if extension == ".pdf":
            return self.process_pdf(file_path)
        elif extension == ".csv":
            return self.process_csv(file_path)
        elif extension == ".txt":
            with open(file_path, "r", encoding="utf-8") as f:
                return self.process_text(f.read(), os.path.basename(file_path))
        else:
            raise ValueError(f"Unsupported file type: {extension}. Supported: .pdf, .csv, .txt")
