def _criar(client, produto):
    return client.post("/produtos", json=produto)


def test_criar_produto(client, produto_exemplo):
    resp = _criar(client, produto_exemplo)

    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] > 0
    assert body["nome"] == produto_exemplo["nome"]
    assert body["descricao"] == produto_exemplo["descricao"]
    assert body["preco"] == produto_exemplo["preco"]
    assert body["quantidade"] == produto_exemplo["quantidade"]
    assert "created_at" in body


def test_criar_produto_invalido_retorna_422(client):
    resp = _criar(client, {"nome": "", "preco": -5, "quantidade": -1})
    assert resp.status_code == 422


def test_listar_produtos_vazio(client):
    resp = client.get("/produtos")
    assert resp.status_code == 200
    assert resp.json() == []


def test_listar_produtos(client, produto_exemplo):
    _criar(client, produto_exemplo)
    _criar(client, {**produto_exemplo, "nome": "Mouse"})

    resp = client.get("/produtos")
    assert resp.status_code == 200
    body = resp.json()
    assert len(body) == 2
    nomes = {p["nome"] for p in body}
    assert nomes == {"Teclado mecânico", "Mouse"}


def test_obter_produto_por_id(client, produto_exemplo):
    criado = _criar(client, produto_exemplo).json()

    resp = client.get(f"/produtos/{criado['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == criado["id"]
    assert resp.json()["nome"] == produto_exemplo["nome"]


def test_obter_produto_inexistente_retorna_404(client):
    resp = client.get("/produtos/9999")
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Produto não encontrado"


def test_atualizar_produto(client, produto_exemplo):
    criado = _criar(client, produto_exemplo).json()

    resp = client.put(
        f"/produtos/{criado['id']}",
        json={"preco": 199.99, "quantidade": 5},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["preco"] == 199.99
    assert body["quantidade"] == 5
    assert body["nome"] == produto_exemplo["nome"]


def test_atualizar_produto_inexistente_retorna_404(client):
    resp = client.put("/produtos/9999", json={"preco": 10.0})
    assert resp.status_code == 404


def test_deletar_produto(client, produto_exemplo):
    criado = _criar(client, produto_exemplo).json()

    resp = client.delete(f"/produtos/{criado['id']}")
    assert resp.status_code == 204

    resp_get = client.get(f"/produtos/{criado['id']}")
    assert resp_get.status_code == 404


def test_deletar_produto_inexistente_retorna_404(client):
    resp = client.delete("/produtos/9999")
    assert resp.status_code == 404


def test_fluxo_crud_completo(client, produto_exemplo):
    criado = _criar(client, produto_exemplo).json()
    produto_id = criado["id"]

    assert client.get(f"/produtos/{produto_id}").status_code == 200

    upd = client.put(f"/produtos/{produto_id}", json={"nome": "Teclado atualizado"})
    assert upd.status_code == 200
    assert upd.json()["nome"] == "Teclado atualizado"

    assert client.delete(f"/produtos/{produto_id}").status_code == 204
    assert client.get(f"/produtos/{produto_id}").status_code == 404
