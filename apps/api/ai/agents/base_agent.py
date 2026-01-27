from langchain_openai import ChatOpenAI
from apps.api.core.config import settings
from apps.api.ai.retrievers.vector_retriever import VectorRetriever
from langchain_groq import ChatGroq

class BaseLegalAgent:

    def __init__(self, temperature: float = 0):
        self.llm = ChatGroq(
                    model="qwen/qwen3-32b",
                    temperature=0,
                    max_tokens=None,
                    reasoning_format="parsed",
                    timeout=None,
                    max_retries=2,
                    api_key=settings.groq_api_key,
                )
        self.retriever = VectorRetriever()

    def retrieve_context(self, query: str, k: int = 5) -> str:
        docs = self.retriever.retrieve(query, k)
        return "\n\n".join([doc.page_content for doc in docs])
