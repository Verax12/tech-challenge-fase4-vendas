# Arquivo: tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from src.database import Base, get_db
from src.main import app

# URL do banco SQLite em memória (destruído ao fim do teste)
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

# Cria engine para teste
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# Cria sessão de teste
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    """Cria as tabelas, retorna a sessão e dropa tudo no final."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session):
    """
    Sobrescreve a dependência get_db do FastAPI para usar o banco de teste
    em vez do banco de produção.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            db_session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    # Limpa o override depois do teste
    app.dependency_overrides.clear()