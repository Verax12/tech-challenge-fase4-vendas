# 🚗 Serviço de Vendas - Tech Challenge Fase 4

Este repositório contém o microsserviço responsável pela **Storefront (Vendas)** da plataforma de revenda de veículos.

Conforme os requisitos do projeto, este serviço foi desenhado para suportar alta demanda, possuindo seu **próprio banco de dados isolado** e operando de forma independente do sistema de backoffice.

## 📋 Funcionalidades

* **Listagem de Veículos:**
    * Disponíveis: Ordenados do mais barato para o mais caro.
    * Vendidos: Histórico de vendas realizadas.
* **Processamento de Vendas:**
    * Registro de intenção de compra (reserva o veículo).
    * Validação de disponibilidade (impede vendas duplicadas).
* **Webhook de Pagamentos:**
    * Endpoint dedicado para receber confirmação ou cancelamento de pagamentos[cite: 10].
    * Atualização automática do status do veículo (Vendido vs Disponível).
* **Integração:**
    * Endpoint para receber novos veículos cadastrados pelo microsserviço principal (Backoffice).

---

## 🛠️ Tecnologias e Dependências

O projeto foi desenvolvido em **Python 3.10+** utilizando **FastAPI**.

### Principais Bibliotecas (`requirements.txt`)
* **FastAPI & Uvicorn:** Framework web de alta performance e servidor ASGI.
* **SQLAlchemy:** ORM para interação com o banco de dados.
* **Psycopg2-binary:** Driver para conexão com PostgreSQL.
* **Pydantic:** Validação de dados e Schemas (Serialização).
* **Pytest & Pytest-cov:** Suite de testes e relatório de cobertura de código.

---

## 📂 Estrutura do Projeto

A arquitetura segue o padrão de camadas para facilitar a manutenção e os testes:

```text
tech-challenge-fase4-vendas/
├── .github/workflows/   # Pipeline de CI/CD (GitHub Actions)
├── src/
│   ├── routers/         # Endpoints da API (Controllers)
│   ├── config.py        # Gerenciamento de variáveis de ambiente
│   ├── database.py      # Configuração da conexão com o Banco
│   ├── main.py          # Entrypoint da aplicação
│   ├── models.py        # Modelos do Banco de Dados (ORM)
│   └── schemas.py       # Modelos de Entrada/Saída (Pydantic)
├── tests/               # Testes Automatizados (Unitários e Integração)
├── docker-compose.yml   # Orquestração dos containers (App + DB)
├── Dockerfile           # Definição da imagem da aplicação
└── requirements.txt     # Lista de dependências
```

* * * * *

Como Rodar o Projeto
-----------------------

A utilize o **Docker**, para garantir que o banco de dados PostgreSQL suba configurado e isolado.

### Pré-requisitos

-   Docker e Docker Compose instalados.

### Passo a Passo (Via Docker)

1.  **Clone o repositório:**

2. ```
    git clone <url-do-seu-repo>
    cd tech-challenge-fase4-vendas

    ```

2.  **Suba o ambiente:** Este comando irá construir a imagem da API e subir o container do banco de dados `vendas_db`.
    ```
    docker-compose up --build

    ```

3.  **Acesse a Documentação (Swagger):** Abra no navegador: `http://localhost:8000/docs`

4.   *Para testar todos os endpoints manualmente.*


6. **Para parar a execução:**

    ```
    docker-compose down
    ```
* * * * *
 Testes Automatizados e Cobertura
-----------------------------------

O projeto possui uma suíte de testes que utiliza um banco de dados em memória (SQLite) para garantir velocidade e isolamento. A cobertura de código é monitorada para atender ao requisito mínimo de **80%**.

### Rodando os Testes (Dentro do Container)

Se o container já estiver rodando, você pode executar os testes dentro dele:

Bash

```
docker exec -it api_vendas_container pytest --cov=src tests/

```

### Rodando os Testes (Localmente)

Se preferir rodar fora do Docker, crie um ambiente virtual, instale as dependências e rode:

1.  **Instalar dependências:**

    Bash

    ```
    pip install -r requirements.txt

    ```

2.  **Executar testes com relatório simples:**

    Bash

    ```
    pytest --cov=src tests/

    ```

3.  **Gerar relatório HTML de cobertura:** Para uma visualização detalhada de quais linhas foram cobertas:

    Bash

    ```
    pytest --cov=src --cov-report=html tests/

    ```

    *Abra o arquivo `htmlcov/index.html` no seu navegador.*

* * * * *

🔌 Endpoints Principais
-----------------------

### Vendas (`/vendas`)

-   `GET /vendas/veiculos/disponiveis`: Lista carros à venda (Ordenados por preço).

-   `GET /vendas/veiculos/vendidos`: Lista carros já vendidos.

-   `POST /vendas/comprar`: Inicia o processo de compra (Status: Pendente).

-   `POST /vendas/veiculos`: (Integração) Recebe cadastro de veículo do Admin.

### Webhook (`/webhook`)

-   `POST /webhook/atualizar-pagamento`: Recebe status do pagamento (Aprovado/Cancelado) e atualiza o estoque.

* * * * *

Comandos Úteis (Resumo)
--------------------------

| Ação | Comando |
| --- | --- |
| **Subir Projeto** | `docker-compose up --build` |
| **Parar Projeto** | `docker-compose down` |
| **Ver Logs** | `docker logs -f api_vendas_container` |
| **Rodar Testes** | `pytest --cov=src tests/` |

Exportar para as Planilhas