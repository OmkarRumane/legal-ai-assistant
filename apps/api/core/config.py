from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Legal Assistant"
    app_env: str = "development"
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"

    # API Keys
    groq_api_key: str | None = None

    # LLM used by the agents. Groq retires models regularly: if every AI step fails with
    # NotFoundError, pick a current model from https://console.groq.com/docs/models
    llm_model: str = "openai/gpt-oss-120b"
    # low / medium / high for reasoning models such as GPT-OSS; empty to leave unset
    llm_reasoning_effort: str = "medium"

    # Modern Pydantic V2 configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",  # Useful if you have extra stuff in your .env
    )


settings = Settings()
