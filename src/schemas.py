from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from src.models import StatusPagamento, StatusVeiculo


# --- Schemas de Veículo ---

class VeiculoBase(BaseModel):
    marca: str
    modelo: str
    ano: int
    cor: str
    preco: float = Field(gt=0, description="O preço deve ser maior que zero")

    @field_validator('ano')
    def ano_valido(cls, v):
        if v < 1886 or v > datetime.now().year + 1:
            raise ValueError('Ano inválido')
        return v


class VeiculoCreate(VeiculoBase):
    # Usado quando o microsserviço principal envia um carro novo pra cá
    pass


class VeiculoResponse(VeiculoBase):
    id: int
    status: StatusVeiculo

    class Config:
        from_attributes = True  # Fundamental para converter do SQLAlchemy para JSON


# --- Schemas de Venda ---

class VendaCreate(BaseModel):
    veiculo_id: int
    cpf_comprador: str


class VendaResponse(BaseModel):
    id: int
    veiculo_id: int
    cpf_comprador: str
    data_venda: datetime
    valor_final: float
    status_pagamento: StatusPagamento

    class Config:
        from_attributes = True


# --- Schema do Webhook (Pagamento) ---

class WebhookPagamento(BaseModel):
    venda_id: int
    status: StatusPagamento
    # O PDF menciona "código do pagamento", aqui simplificamos usando o ID da venda
    # mas em produção real, poderia ser um transaction_id do gateway.