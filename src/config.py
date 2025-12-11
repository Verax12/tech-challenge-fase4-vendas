# Arquivo: src/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://admin:secret@localhost:5432/vendas_db"

    class Config:
        env_file = ".env"

settings = Settings()