"""
Initialize FAISS Vector Store for AI Legal Assistant

This script:
- Creates vector store directory
- Initializes FAISS index
- Optionally preloads documents

Run:
    uv run python scripts/init_vector_store.py
"""

import sys
from pathlib import Path
import os
from langchain_core.documents import Document

# Add workspace root to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from apps.api.db.vector_store import VectorStore

VECTOR_DB_PATH = "./data/vector_db"


def init_vector_store():
    os.makedirs(VECTOR_DB_PATH, exist_ok=True)

    vector_store = VectorStore()

    if vector_store.db is not None:
        print(" Vector store already initialized")
        return

    print(" Initializing empty vector store...")

    # Create a dummy document to bootstrap FAISS
    dummy_doc = Document(
        page_content="Vector store initialized for AI Legal Assistant.",
        metadata={"system": "init"}
    )

    vector_store.add_documents([dummy_doc])

    print(" Vector store initialized successfully")


if __name__ == "__main__":
    init_vector_store()
