from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    # App
    APP_NAME: str = "fastapi-rag"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Postgres
    DATABASE_URL: str = Field(..., env="DATABASE_URL")

    # Qdrant
    QDRANT_URL: str = Field("http://qdrant:6333", env="QDRANT_URL")
    QDRANT_API_KEY: Optional[str] = Field(None, env="QDRANT_API_KEY")
    QDRANT_COLLECTION: str = Field("documents", env="QDRANT_COLLECTION")

    # Redis
    REDIS_URL: str = Field("redis://redis:6379/0", env="REDIS_URL")

    # OpenAI (optional)
    OPENAI_API_KEY: Optional[str] = Field(None, env="OPENAI_API_KEY")
    OPENAI_MODEL: str = Field("gpt-4o-mini", env="OPENAI_MODEL")

    # Embedding config
    EMBEDDING_PROVIDER: str = Field("openai", env="EMBEDDING_PROVIDER")
    LOCAL_EMBEDDING_MODEL: str = Field("all-MiniLM-L6-v2", env="LOCAL_EMBEDDING_MODEL")

    class Config:
        env_file = ".env"
        case_sensitive = False


# Force cast to plain strings
settings = Settings()
settings.QDRANT_URL = str(settings.QDRANT_URL)
settings.DATABASE_URL = str(settings.DATABASE_URL)
settings.REDIS_URL = str(settings.REDIS_URL)
