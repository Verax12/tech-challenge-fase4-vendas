# Arquivo: src/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from src.database import Base


# Enums para padronizar os status (evita digitar "vendido" errado)
class StatusVeiculo(str, enum.Enum):
    DISPONIVEL = "disponivel"
    RESERVADO = "reservado"  # Enquanto aguarda pagamento
    VENDIDO = "vendido"


class StatusPagamento(str, enum.Enum):
    PENDENTE = "pendente"
    APROVADO = "aprovado"
    CANCELADO = "cancelado"


class Veiculo(Base):
    __tablename__ = "veiculos"

    id = Column(Integer, primary_key=True, index=True)
    marca = Column(String, index=True)
    modelo = Column(String, index=True)
    ano = Column(Integer)
    cor = Column(String)
    preco = Column(Float)  # Fundamental para a ordenação pedida no PDF
    status = Column(String, default=StatusVeiculo.DISPONIVEL.value)

    # Relacionamento para saber quem comprou (se houver venda)
    venda = relationship("Venda", back_populates="veiculo", uselist=False)


class Venda(Base):
    __tablename__ = "vendas"

    id = Column(Integer, primary_key=True, index=True)
    veiculo_id = Column(Integer, ForeignKey("veiculos.id"), unique=True)
    cpf_comprador = Column(String)  # Item obrigatório [cite: 9]
    data_venda = Column(DateTime, default=datetime.utcnow)
    valor_final = Column(Float)
    status_pagamento = Column(String, default=StatusPagamento.PENDENTE.value)

    # Relacionamento reverso
    veiculo = relationship("Veiculo", back_populates="venda")