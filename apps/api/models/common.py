"""Types shared by several model modules."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

Severity = Literal["Low", "Medium", "High"]


def _strip_defaults(schema: dict[str, Any]) -> None:
    for prop in schema.get("properties", {}).values():
        prop.pop("default", None)


class LLMOutput(BaseModel):
    """Base for models the LLM fills in.

    They are requested with Groq's strict structured outputs (see core.llm.structured_output),
    which require every field and allow no "default" keywords in the JSON schema. Python-side
    defaults still work when the app builds these models itself; nullable fields stay nullable.
    """

    model_config = ConfigDict(json_schema_extra=_strip_defaults)
