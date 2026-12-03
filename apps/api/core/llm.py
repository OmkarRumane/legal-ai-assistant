"""One shared chat-model client for the whole API process."""

from functools import lru_cache
from typing import Any

from langchain_groq import ChatGroq

from apps.api.core.config import settings


@lru_cache(maxsize=1)
def get_llm() -> ChatGroq:
    if not settings.groq_api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not set. Add it to .env (see .env.example)."
        )
    options = {}
    if settings.llm_reasoning_effort:
        # GPT-OSS models take reasoning_effort (low/medium/high); they reject reasoning_format
        options["reasoning_effort"] = settings.llm_reasoning_effort
    return ChatGroq(
        model=settings.llm_model,
        temperature=0,
        max_retries=2,
        timeout=120,
        api_key=settings.groq_api_key,
        **options,
    )


def structured_output(llm: Any, schema: type) -> Any:
    """A runnable whose .invoke(prompt) returns a validated instance of `schema`.

    Uses Groq's strict JSON-schema structured outputs (constrained decoding) instead of
    forced tool calls: GPT-OSS models intermittently reject forced tool calls with
    400 tool_use_failed. Models the LLM fills in should subclass models.common.LLMOutput.
    """
    return llm.with_structured_output(schema, method="json_schema", strict=True)
