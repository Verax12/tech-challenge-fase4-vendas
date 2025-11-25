# Arquivo: tests/test_vendas.py

def test_health_check(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "vendas-service"}


def test_fluxo_completo_venda(client):
    """
    Testa o ciclo de vida completo:
    1. Recebe veículo (Integração)
    2. Lista veículos
    3. Compra
    4. Confirma Pagamento (Webhook)
    5. Verifica se foi vendido
    """

    # 1. SETUP: Cria um veículo (Simulando o microsserviço principal)
    veiculo_payload = {
        "marca": "Toyota", "modelo": "Corolla", "ano": 2022,
        "cor": "Preto", "preco": 120000.00
    }
    resp_create = client.post("/vendas/veiculos", json=veiculo_payload)
    assert resp_create.status_code == 201
    veiculo_id = resp_create.json()["id"]

    # 2. LISTAR: Verifica se aparece como disponível
    resp_list = client.get("/vendas/veiculos/disponiveis")
    assert resp_list.status_code == 200
    assert len(resp_list.json()) == 1
    assert resp_list.json()[0]["modelo"] == "Corolla"

    # 3. COMPRAR: Efetua a compra
    venda_payload = {"veiculo_id": veiculo_id, "cpf_comprador": "123.456.789-00"}
    resp_buy = client.post("/vendas/comprar", json=venda_payload)
    assert resp_buy.status_code == 201
    venda_id = resp_buy.json()["id"]

    # Verifica se saiu da lista de disponíveis (pois agora está RESERVADO)
    resp_list_after = client.get("/vendas/veiculos/disponiveis")
    assert len(resp_list_after.json()) == 0

    # 4. WEBHOOK: Confirma pagamento APROVADO
    webhook_payload = {"venda_id": venda_id, "status": "aprovado"}
    resp_webhook = client.post("/webhook/atualizar-pagamento", json=webhook_payload)
    assert resp_webhook.status_code == 200

    # 5. VERIFICAÇÃO FINAL: Deve estar na lista de vendidos
    resp_vendidos = client.get("/vendas/veiculos/vendidos")
    assert len(resp_vendidos.json()) == 1
    assert resp_vendidos.json()[0]["id"] == veiculo_id


def test_ordenacao_por_preco(client):
    """
    Requisito: Listagem deve ser ordenada do mais barato para o mais caro.
    """
    # Cria carro caro
    client.post("/vendas/veiculos", json={
        "marca": "Ferrari", "modelo": "Spider", "ano": 2023, "cor": "Vermelho", "preco": 3000000.00
    })
    # Cria carro barato
    client.post("/vendas/veiculos", json={
        "marca": "Fiat", "modelo": "Uno", "ano": 2010, "cor": "Branco", "preco": 15000.00
    })

    response = client.get("/vendas/veiculos/disponiveis")
    lista = response.json()

    assert len(lista) == 2
    # O primeiro da lista deve ser o Uno (mais barato)
    assert lista[0]["modelo"] == "Uno"
    assert lista[1]["modelo"] == "Spider"


def test_cancelamento_venda(client):
    """
    Testa se o veículo volta a ficar disponível se o pagamento for cancelado.
    """
    # 1. Cria veículo e inicia compra
    v_resp = client.post("/vendas/veiculos", json={
        "marca": "Honda", "modelo": "Civic", "ano": 2020, "cor": "Prata", "preco": 80000.00
    })
    v_id = v_resp.json()["id"]

    compra_resp = client.post("/vendas/comprar", json={"veiculo_id": v_id, "cpf_comprador": "999.999.999-99"})
    venda_id = compra_resp.json()["id"]

    # 2. Envia Webhook CANCELADO
    client.post("/webhook/atualizar-pagamento", json={"venda_id": venda_id, "status": "cancelado"})

    # 3. Verifica se voltou para disponíveis
    resp_disp = client.get("/vendas/veiculos/disponiveis")
    modelos = [v["modelo"] for v in resp_disp.json()]
    assert "Civic" in modelos