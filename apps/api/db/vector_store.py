import os
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from apps.api.ai.embeddings.embedding_factory import get_embedding_model
VECTOR_DB_PATH = "./data/vector_db"


class VectorStore:

    def __init__(self):
        self.embedding = get_embedding_model()
        self.db = None

        # Only load if the vector store index file exists
        if os.path.exists(os.path.join(VECTOR_DB_PATH, "index.faiss")):
            self.db = FAISS.load_local(
                VECTOR_DB_PATH,
                self.embedding,
                allow_dangerous_deserialization=True
            )

    def add_documents(self, documents: list[Document]):
        if self.db is None:
            self.db = FAISS.from_documents(documents, self.embedding)
        else:
            self.db.add_documents(documents)

        self.db.save_local(VECTOR_DB_PATH)

    def similarity_search(self, query: str, k: int = 5):
        if not self.db:
            raise ValueError("Vector store is empty")

        return self.db.similarity_search(query, k=k)
