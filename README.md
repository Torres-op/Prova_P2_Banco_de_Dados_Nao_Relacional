# API REST de Produtos — Banco de Dados Relacional

API REST completa para gerenciamento de **produtos**, desenvolvida com **FastAPI**
e persistência em um banco de dados **relacional (PostgreSQL)** executado em
container **Docker**. O projeto implementa as operações **CRUD** completas e
possui **testes automatizados** com **Pytest**.

## Descrição do projeto

A aplicação expõe uma API para o gerenciamento da entidade de negócio
**Produto**, com os campos:

| Campo        | Tipo     | Descrição                               |
| ------------ | -------- | --------------------------------------- |
| `id`         | int      | Identificador único (chave primária)    |
| `nome`       | string   | Nome do produto (obrigatório)           |
| `descricao`  | string   | Descrição (opcional)                    |
| `preco`      | float    | Preço (obrigatório, > 0)                |
| `quantidade` | int      | Quantidade em estoque (≥ 0)             |
| `created_at` | datetime | Data de criação (automático)            |
| `updated_at` | datetime | Data da última atualização (automático) |

Todas as operações persistem e consultam dados **diretamente no PostgreSQL**.

### Tecnologias

- **FastAPI** — framework web da API
- **SQLAlchemy 2.0** — ORM / acesso ao banco
- **PostgreSQL 16** — banco de dados relacional (em Docker)
- **Pydantic v2** — validação de dados
- **Pytest** — testes automatizados
- **Docker / Docker Compose** — containerização e orquestração

### Endpoints

| Método   | Rota             | Descrição                   | Sucesso |
| -------- | ---------------- | --------------------------- | ------- |
| `POST`   | `/produtos`      | Cria um produto             | 201     |
| `GET`    | `/produtos`      | Lista todos os produtos     | 200     |
| `GET`    | `/produtos/{id}` | Consulta um produto pelo id | 200     |
| `PUT`    | `/produtos/{id}` | Atualiza um produto         | 200     |
| `DELETE` | `/produtos/{id}` | Remove um produto           | 204     |
| `GET`    | `/health`        | Verificação de saúde        | 200     |

Quando um produto não existe, a API responde com **404**. Dados inválidos
resultam em **422** (validação).

## Estrutura do projeto

```
.
├── app/
│   ├── config.py       # Configuração via variáveis de ambiente
│   ├── database.py     # Conexão SQLAlchemy
│   ├── models.py       # Modelo ORM (tabela produtos)
│   ├── schemas.py      # Schemas Pydantic (entrada/saída)
│   ├── crud.py         # Operações de acesso a dados
│   └── main.py         # Aplicação FastAPI e rotas
├── tests/
│   ├── conftest.py     # Fixtures do Pytest
│   └── test_produtos.py# Testes das operações CRUD
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

## Configuração (variáveis de ambiente)

A aplicação se conecta ao banco por meio de variáveis de ambiente. Copie o
arquivo de exemplo e ajuste se necessário:

```bash
cp .env.example .env
```

| Variável            | Padrão        | Descrição                               |
| ------------------- | ------------- | --------------------------------------- |
| `POSTGRES_USER`     | `postgres`    | Usuário do banco                        |
| `POSTGRES_PASSWORD` | `postgres`    | Senha do banco                          |
| `POSTGRES_DB`       | `produtos_db` | Nome do banco                           |
| `POSTGRES_HOST`     | `db`          | Host do banco (serviço do compose)      |
| `POSTGRES_PORT`     | `5432`        | Porta do banco                          |
| `DATABASE_URL`      | _(opcional)_  | URL completa; sobrescreve as anteriores |

## Como executar a aplicação (Docker)

Pré-requisito: **Docker** e **Docker Compose** instalados.

```bash
# Na raiz do projeto, sobe a API + o banco PostgreSQL
docker compose up --build
```

A API ficará disponível em:

- **http://localhost:8000** — raiz
- **http://localhost:8000/docs** — documentação interativa (Swagger UI)
- **http://localhost:8000/redoc** — documentação alternativa (ReDoc)

Para parar e remover os containers:

```bash
docker compose down

# Para também remover os dados do banco (volume):
docker compose down -v
```

### Exemplos de uso (curl)

```bash
# Criar
curl -X POST http://localhost:8000/produtos \
  -H "Content-Type: application/json" \
  -d '{"nome":"Teclado","descricao":"ABNT2","preco":299.90,"quantidade":10}'

# Listar
curl http://localhost:8000/produtos

# Consultar por id
curl http://localhost:8000/produtos/1

# Atualizar
curl -X PUT http://localhost:8000/produtos/1 \
  -H "Content-Type: application/json" \
  -d '{"preco":199.99,"quantidade":5}'

# Remover
curl -X DELETE http://localhost:8000/produtos/1
```

## Como executar os testes

Os testes validam **todas as operações CRUD**, verificando tanto os **códigos
de resposta HTTP** quanto os **dados retornados** pela API.

Por padrão, os testes utilizam um banco **SQLite** isolado, permitindo executá-los
**sem depender do Docker/PostgreSQL**.

### Opção 1 — Localmente (SQLite, sem Docker)

```bash
# (recomendado) crie e ative um ambiente virtual
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate

# Instale as dependências
pip install -r requirements.txt

# Execute os testes
python -m pytest
```

### Opção 2 — Contra o PostgreSQL real

Com o banco em execução (`docker compose up db`), aponte os testes para ele:

```bash
# Linux/macOS
export TEST_DATABASE_URL="postgresql+psycopg2://postgres:postgres@localhost:5432/produtos_db"
python -m pytest

# Windows (PowerShell)
$env:TEST_DATABASE_URL="postgresql+psycopg2://postgres:postgres@localhost:5432/produtos_db"
python -m pytest
```

> ⚠️ **Atenção:** os testes recriam (drop/create) a tabela `produtos` a cada
> execução. Se você apontar `TEST_DATABASE_URL` para o **mesmo banco usado pela
> API em execução** (`produtos_db`), os dados da API serão apagados e o
> container `api` passará a responder **500** até ser reiniciado
> (`docker compose restart api`), pois a tabela é removida ao final dos testes.
> Para evitar isso, use um **banco dedicado de testes**, por exemplo:
>
> ```bash
> docker compose exec db psql -U postgres -c "CREATE DATABASE produtos_test_db;"
> export TEST_DATABASE_URL="postgresql+psycopg2://postgres:postgres@localhost:5432/produtos_test_db"
> ```

## Cobertura dos testes

- **Create**: criação válida (201) e dados inválidos (422)
- **Read**: lista vazia, listagem, consulta por id e id inexistente (404)
- **Update**: atualização parcial (200) e id inexistente (404)
- **Delete**: remoção (204), confirmação da remoção e id inexistente (404)
- **Fluxo completo**: CRUD de ponta a ponta
