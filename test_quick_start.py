#!/usr/bin/env python3
"""
test_quick_start.py
===================
Run this after starting the server to test the full pipeline.

Usage:
    1. Start the server: uvicorn app.main:app --reload
    2. In another terminal: python test_quick_start.py

This script will:
1. Upload the sample portfolio document
2. Upload the sample CSV holdings
3. Ask a question using RAG
4. Generate a summary
5. Generate a risk note
"""

import requests
import json

BASE_URL = "http://localhost:8000"


def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def test_health():
    """Check if the server is running."""
    print_section("1. Health Check")
    try:
        r = requests.get(f"{BASE_URL}/health")
        print(f"Status: {r.json()}")
        return True
    except requests.ConnectionError:
        print("ERROR: Server is not running!")
        print("Start it with: uvicorn app.main:app --reload")
        return False


def test_upload_txt():
    """Upload the sample portfolio text file."""
    print_section("2. Upload Portfolio Document (TXT)")
    with open("sample_data/john_smith_portfolio.txt", "rb") as f:
        r = requests.post(
            f"{BASE_URL}/documents/upload",
            files={"file": ("john_smith_portfolio.txt", f, "text/plain")},
            data={"client_name": "John Smith", "description": "Q1 2025 Portfolio Summary"},
        )
    result = r.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    return result


def test_upload_csv():
    """Upload the sample holdings CSV."""
    print_section("3. Upload Holdings Data (CSV)")
    with open("sample_data/john_smith_holdings.csv", "rb") as f:
        r = requests.post(
            f"{BASE_URL}/documents/upload",
            files={"file": ("john_smith_holdings.csv", f, "text/csv")},
            data={"client_name": "John Smith", "description": "Current holdings detail"},
        )
    result = r.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    return result


def test_list_documents():
    """List all uploaded documents."""
    print_section("4. List All Documents")
    r = requests.get(f"{BASE_URL}/documents/")
    result = r.json()
    print(f"Found {len(result)} documents:")
    for doc in result:
        print(f"  - {doc['filename']} ({doc['num_chunks']} chunks) — Client: {doc['client_name']}")
    return result


def test_ask_question():
    """Ask a question using RAG."""
    print_section("5. Ask a Question (RAG)")
    r = requests.post(
        f"{BASE_URL}/query/ask",
        json={
            "question": "What is John Smith's current asset allocation and what are his top holdings?",
            "client_name": "John Smith",
            "top_k": 5,
        },
    )
    result = r.json()
    print(f"Answer:\n{result['answer']}\n")
    print(f"Sources used: {len(result['sources'])}")
    for src in result["sources"]:
        print(f"  - {src['document_filename']} (similarity: {src['similarity_score']})")
    return result


def test_risk_note():
    """Generate a risk note."""
    print_section("6. Generate Risk Note")
    r = requests.post(
        f"{BASE_URL}/query/risk-note",
        json={
            "question": "Generate a risk assessment for John Smith's portfolio",
            "client_name": "John Smith",
            "top_k": 5,
        },
    )
    result = r.json()
    print(f"Risk Note:\n{result['risk_note']}")
    return result


if __name__ == "__main__":
    print("\n🚀 AI Financial Advisor Assistant — Quick Start Test\n")

    if not test_health():
        exit(1)

    test_upload_txt()
    test_upload_csv()
    test_list_documents()
    test_ask_question()
    test_risk_note()

    print_section("✅ All Tests Complete!")
    print("Your RAG pipeline is working! Try the interactive docs at:")
    print(f"  {BASE_URL}/docs")
