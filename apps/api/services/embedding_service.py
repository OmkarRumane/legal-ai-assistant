from langchain_core.documents import Document
from apps.api.ai.chunking.legal_chunker import chunk_legal_text
from apps.api.db.vector_store import VectorStore


class EmbeddingService:

    def __init__(self):
        self.vector_store = VectorStore()

    def embed_document(self, document_id: str, text: str):
        chunks = chunk_legal_text(text)

        documents = [
            Document(
                page_content=chunk,
                metadata={"document_id": document_id}
            )
            for chunk in chunks
        ]

        self.vector_store.add_documents(documents)
