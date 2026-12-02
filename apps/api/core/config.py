from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AI Legal Assistant"
    app_env: str = "development"
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"

    # API Keys
    openai_api_key: str | None = None
    groq_api_key: str | None = None

    # LLM used by the analysis agents
    llm_model: str = "qwen/qwen3-32b"

    # Modern Pydantic V2 configuration
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8",
        extra="ignore"  # Useful if you have extra stuff in your .env
    )

settings = Settings()