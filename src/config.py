# Arquivo: src/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Define a URL padrão caso não encontre a var de ambiente (útil para testes locais sem docker)
    DATABASE_URL: str = "postgresql://admin:secret@localhost:5432/vendas_db"

    class Config:
        env_file = ".env"

settings = Settings()