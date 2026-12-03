from unittest.mock import patch

from apps.api.core import llm
from apps.api.core.config import Settings


def build(**settings):
    llm.get_llm.cache_clear()
    with (
        patch.object(llm, "settings", Settings(groq_api_key="test-key", **settings)),
        patch.object(llm, "ChatGroq") as chat,
    ):
        llm.get_llm()
    llm.get_llm.cache_clear()
    return chat.call_args.kwargs


def test_default_model_is_current_and_uses_reasoning_effort():
    kwargs = build()
    assert kwargs["model"] == "openai/gpt-oss-120b"
    assert kwargs["reasoning_effort"] == "medium"
    assert "reasoning_format" not in kwargs  # GPT-OSS models reject it


def test_model_and_effort_can_be_overridden_or_disabled():
    kwargs = build(llm_model="qwen/qwen3.8-27b", llm_reasoning_effort="")
    assert kwargs["model"] == "qwen/qwen3.8-27b"
    assert "reasoning_effort" not in kwargs
