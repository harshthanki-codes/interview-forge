from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    ANTHROPIC_API_KEY: str
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@db:5432/interviewforge"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    REDIS_URL: str = "redis://redis:6379/0"
    CACHE_TTL: int = 3600  # 1 hour; questions don't change often

    class Config:
        env_file = ".env"


settings = Settings()
