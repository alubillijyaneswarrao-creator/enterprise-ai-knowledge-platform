import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    PROJECT_NAME: str = "Enterprise AI Knowledge Platform"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    JWT_SECRET_KEY: str = "super_secret_jwt_signing_key_change_me_in_production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8001"
    ]

    WEBSOCKET_PORT: int = 8001
    REDIS_PUB_SUB_CHANNEL: str = "enterprise-ai-notifications"

    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres_password_secure@localhost:5432/enterprise_ai_db"
    
    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_API_KEY: str = "qdrant_api_key_secure_change_me"

    REDIS_URL: str = "redis://localhost:6379/0"

    AWS_ACCESS_KEY_ID: str = "mock_aws_access_key"
    AWS_SECRET_ACCESS_KEY: str = "mock_aws_secret_key"
    AWS_REGION: str = "us-east-1"
    AWS_S3_BUCKET_NAME: str = "enterprise-ai-docs-bucket"
    AWS_S3_ENDPOINT_URL: str = "http://localhost:4566"

    OPENAI_API_KEY: str = "sk-proj-mockopenaiapikeyhereforlocaldevrun"
    ANTHROPIC_API_KEY: str = "sk-ant-mockanthropicapikeyhereforlocaldevrun"
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 100
    PROMPT_INJECTION_THRESHOLD: float = 0.85

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

settings = Settings()