from fastapi import FastAPI
from src.database import engine, Base
from src.routers import vendas, webhook

# 1. Cria as tabelas no banco de dados automaticamente ao iniciar
# Em produção real, usaria Alembic (migrations), mas para o Tech Challenge isso é aceito e prático.
Base.metadata.create_all(bind=engine)

# 2. Inicializa o App
app = FastAPI(
    title="API de Vendas de Veículos",
    description="Microsserviço responsável por vendas e listagem de veículos.",
    version="1.0.0"
)

# 3. Registra as Rotas
app.include_router(vendas.router)
app.include_router(webhook.router)

@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "vendas-service"}