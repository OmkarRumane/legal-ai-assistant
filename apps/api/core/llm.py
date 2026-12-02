"""One shared chat-model client for the whole API process."""

from functools import lru_cache

from langchain_groq import ChatGroq

from apps.api.core.config import settings


@lru_cache(maxsize=1)
def get_llm() -> ChatGroq:
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not set. Add it to .env (see .env.example).")
    return ChatGroq(
        model=settings.llm_model,
        temperature=0,
        max_retries=2,
        timeout=120,
        reasoning_format="parsed",
        api_key=settings.groq_api_key,
    )
