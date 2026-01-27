from apps.api.db.vector_store import VectorStore


class VectorRetriever:

    def __init__(self):
        self.vector_store = VectorStore()

    def retrieve(self, query: str, k: int = 5):
        return self.vector_store.similarity_search(query, k)
