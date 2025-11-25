# Arquivo: src/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from src.config import settings

# Cria o motor de conexão
engine = create_engine(settings.DATABASE_URL)

# Cria a fábrica de sessões (cada requisição usa uma sessão dessa)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para nossos models herdarem
Base = declarative_base()

# Função utilitária para pegar a conexão no endpoint (Dependency Injection)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()