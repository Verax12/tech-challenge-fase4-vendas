from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from src.database import get_db
from src.models import Venda, Veiculo, StatusPagamento, StatusVeiculo
from src.schemas import WebhookPagamento

router = APIRouter(prefix="/webhook", tags=["Webhook Pagamento"])


@router.post("/atualizar-pagamento", status_code=status.HTTP_200_OK)
def atualizar_status_pagamento(payload: WebhookPagamento, db: Session = Depends(get_db)):
    """
    Recebe a confirmação ou cancelamento do pagamento.
    - Se APROVADO: Confirma a venda e marca veículo como VENDIDO.
    - Se CANCELADO: Cancela a venda e devolve o veículo para DISPONIVEL.
    """
    # 1. Busca a venda pelo ID
    venda = db.query(Venda).filter(Venda.id == payload.venda_id).first()

    if not venda:
        raise HTTPException(status_code=404, detail="Venda não encontrada")

    # 2. Busca o veículo associado
    veiculo = db.query(Veiculo).filter(Veiculo.id == venda.veiculo_id).first()

    # 3. Atualiza o status do pagamento na tabela de Vendas
    venda.status_pagamento = payload.status.value

    # 4. Lógica de Negócio: Atualiza o status do Veículo
    if payload.status == StatusPagamento.APROVADO:
        veiculo.status = StatusVeiculo.VENDIDO.value
        print(f"Venda {venda.id} APROVADA. Veículo {veiculo.id} marcado como VENDIDO.")

    elif payload.status == StatusPagamento.CANCELADO:
        veiculo.status = StatusVeiculo.DISPONIVEL.value
        print(f"Venda {venda.id} CANCELADA. Veículo {veiculo.id} voltou para DISPONIVEL.")

    # Salva tudo
    db.commit()

    return {"message": "Processado com sucesso", "novo_status_venda": venda.status_pagamento}