from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from src.database import get_db
from src.models import Veiculo, Venda, StatusVeiculo, StatusPagamento
from src.schemas import VeiculoCreate, VeiculoResponse, VendaCreate, VendaResponse

router = APIRouter(prefix="/vendas", tags=["Vendas"])


# --- ENDPOINT DE INTEGRAÇÃO (Recebe dados do Microsserviço Principal) ---
@router.post("/veiculos", response_model=VeiculoResponse, status_code=status.HTTP_201_CREATED)
def receber_veiculo_integracao(veiculo_in: VeiculoCreate, db: Session = Depends(get_db)):
    """
    Recebe um novo veículo enviado pelo sistema principal.
    Necessário para popular o banco deste serviço.
    """
    novo_veiculo = Veiculo(
        marca=veiculo_in.marca,
        modelo=veiculo_in.modelo,
        ano=veiculo_in.ano,
        cor=veiculo_in.cor,
        preco=veiculo_in.preco,
        status=StatusVeiculo.DISPONIVEL.value
    )
    db.add(novo_veiculo)
    db.commit()
    db.refresh(novo_veiculo)
    return novo_veiculo


# --- LISTAGEM DE VEÍCULOS DISPONÍVEIS ---
@router.get("/veiculos/disponiveis", response_model=List[VeiculoResponse])
def listar_veiculos_a_venda(db: Session = Depends(get_db)):
    """
    Lista veículos à venda, ordenados por preço (do mais barato para o mais caro).
    Requisito do PDF.
    """
    veiculos = db.query(Veiculo) \
        .filter(Veiculo.status == StatusVeiculo.DISPONIVEL.value) \
        .order_by(Veiculo.preco.asc()) \
        .all()
    return veiculos


# --- LISTAGEM DE VEÍCULOS VENDIDOS ---
@router.get("/veiculos/vendidos", response_model=List[VeiculoResponse])
def listar_veiculos_vendidos(db: Session = Depends(get_db)):
    """
    Lista veículos vendidos, ordenados por preço.
    Requisito do PDF.
    """
    veiculos = db.query(Veiculo) \
        .filter(Veiculo.status == StatusVeiculo.VENDIDO.value) \
        .order_by(Veiculo.preco.asc()) \
        .all()
    return veiculos


# --- EFETUAR VENDA ---
@router.post("/comprar", response_model=VendaResponse, status_code=status.HTTP_201_CREATED)
def criar_venda(venda_in: VendaCreate, db: Session = Depends(get_db)):
    """
    Registra a intenção de compra.
    Muda o status do veículo para RESERVADO até o webhook confirmar o pagamento.
    """
    # 1. Busca o veículo
    veiculo = db.query(Veiculo).filter(Veiculo.id == venda_in.veiculo_id).first()

    if not veiculo:
        raise HTTPException(status_code=404, detail="Veículo não encontrado")

    # 2. Verifica se está disponível
    if veiculo.status != StatusVeiculo.DISPONIVEL.value:
        raise HTTPException(status_code=400, detail="Veículo não está disponível para venda")

    # 3. Cria o registro da venda
    nova_venda = Venda(
        veiculo_id=veiculo.id,
        cpf_comprador=venda_in.cpf_comprador,
        valor_final=veiculo.preco,
        status_pagamento=StatusPagamento.PENDENTE.value
    )

    # 4. Atualiza o status do veículo para RESERVADO
    veiculo.status = StatusVeiculo.RESERVADO.value

    db.add(nova_venda)
    db.add(veiculo)  # Atualiza o veículo na mesma transação
    db.commit()
    db.refresh(nova_venda)

    return nova_venda