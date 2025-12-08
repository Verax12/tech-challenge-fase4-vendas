from fastapi import FastAPI
from src.database import engine, Base
from src.routers import vendas, webhook

app = FastAPI(
    title="API de Vendas de Veículos",
    description="Microsserviço responsável por vendas e listagem de veículos.",
    version="1.0.0"
)

@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

app.include_router(vendas.router)
app.include_router(webhook.router)

@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "vendas-service"}