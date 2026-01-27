from langchain_huggingface import HuggingFaceEmbeddings
from apps.api.core.config import settings


def get_embedding_model():
    """
    Get embedding model using HuggingFace.
    Groq doesn't provide embedding APIs, so we use a lightweight open-source embedding model instead.
    """
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"}
    )