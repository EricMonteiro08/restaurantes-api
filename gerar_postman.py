import json


def req(nome, metodo, caminho, token=None, corpo=None, status=200, testes=None, salvar=None):
    r = {
        "method": metodo,
        "header": [{"key": "Content-Type", "value": "application/json"}] if corpo is not None else [],
        "url": "{{baseUrl}}" + caminho,
        "auth": (
            {"type": "bearer", "bearer": [{"key": "token", "value": "{{" + token + "}}", "type": "string"}]}
            if token
            else {"type": "noauth"}
        ),
    }
    if corpo is not None:
        r["body"] = {
            "mode": "raw",
            "raw": json.dumps(corpo, ensure_ascii=False),
            "options": {"raw": {"language": "json"}},
        }
    js = [f'pm.test("Status {status}", function () {{ pm.response.to.have.status({status}); }});']
    if status >= 400:
        js.append(
            'pm.test("Erro no padrão JSON", function () { const j = pm.response.json(); '
            'pm.expect(j).to.have.property("codigo"); pm.expect(j).to.have.property("mensagem"); });'
        )
    js += testes or []
    if salvar:
        js.append(f'pm.collectionVariables.set("{salvar[0]}", {salvar[1]});')
    return {
        "name": nome,
        "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": js}}],
        "request": r,
    }


def pasta(nome, itens):
    return {"name": nome, "item": itens}


auth = pasta("1 - Auth", [
    req("T01 Login gerente válido", "POST", "/auth/login",
        corpo={"email": "gerente@rede.com", "senha": "Senha@123"},
        testes=['pm.test("Retorna accessToken", function () { pm.expect(pm.response.json()).to.have.property("accessToken"); });'],
        salvar=("tokenGerente", "pm.response.json().accessToken")),
    req("T02 Login cliente válido", "POST", "/auth/login",
        corpo={"email": "cliente@rede.com", "senha": "Senha@123"},
        salvar=("tokenCliente", "pm.response.json().accessToken")),
    req("T03 Listar usuários como gerente", "GET", "/usuarios", token="tokenGerente",
        testes=['pm.test("Retorna lista", function () { pm.expect(pm.response.json()).to.be.an("array"); });']),
])

produtos = pasta("2 - Produtos", [
    req("T04 Listar unidades", "GET", "/unidades", token="tokenGerente"),
    req("T05 Criar produto", "POST", "/produtos", token="tokenGerente", status=201,
        corpo={"nome": "Sobremesa", "descricao": "Pudim", "preco_base": 15.5},
        salvar=("produtoId", "pm.response.json().id")),
    req("T06 Buscar produto criado", "GET", "/produtos/{{produtoId}}", token="tokenGerente",
        testes=['pm.test("Retorna o produto criado", function () { pm.expect(pm.response.json().id).to.eql(Number(pm.collectionVariables.get("produtoId"))); });']),
    req("T07 Atualizar produto", "PUT", "/produtos/{{produtoId}}", token="tokenGerente",
        corpo={"nome": "Sobremesa especial", "descricao": "Pudim", "preco_base": 18},
        testes=['pm.test("Nome atualizado", function () { pm.expect(pm.response.json().nome).to.eql("Sobremesa especial"); });']),
])

estoque = pasta("3 - Estoque", [
    req("T08 Saldo da unidade 1", "GET", "/estoque/unidades/1", token="tokenGerente",
        testes=['pm.test("Lista saldos", function () { pm.expect(pm.response.json().length).to.be.above(0); });']),
    req("T09 Entrada de estoque", "POST", "/estoque/movimentos", token="tokenGerente", status=201,
        corpo={"unidade_id": 2, "produto_id": 4, "tipo": "ENTRADA", "quantidade": 5, "motivo": "Reposição"},
        testes=['pm.test("Saldo atualizado", function () { pm.expect(pm.response.json().quantidade).to.be.at.least(5); });']),
])

erros = pasta("4 - Erros", [
    req("T10 Login com senha errada (401)", "POST", "/auth/login", status=401,
        corpo={"email": "gerente@rede.com", "senha": "errada"}),
    req("T11 Listar usuários sem token (401)", "GET", "/usuarios", status=401),
    req("T12 Listar usuários como cliente (403)", "GET", "/usuarios", token="tokenCliente", status=403),
    req("T13 Login com e-mail inválido (422)", "POST", "/auth/login", status=422,
        corpo={"email": "abc", "senha": "x"}),
    req("T14 Criar produto sem nome (422)", "POST", "/produtos", token="tokenGerente", status=422,
        corpo={"preco_base": 10}),
    req("T15 Produto inexistente (404)", "GET", "/produtos/99999", token="tokenGerente", status=404),
    req("T16 Saída acima do saldo (409)", "POST", "/estoque/movimentos", token="tokenGerente", status=409,
        corpo={"unidade_id": 2, "produto_id": 4, "tipo": "SAIDA", "quantidade": 1000},
        testes=['pm.test("Código ESTOQUE_INSUFICIENTE", function () { pm.expect(pm.response.json().codigo).to.eql("ESTOQUE_INSUFICIENTE"); });']),
    req("T17 Quantidade negativa (422)", "POST", "/estoque/movimentos", token="tokenGerente", status=422,
        corpo={"unidade_id": 1, "produto_id": 1, "tipo": "ENTRADA", "quantidade": -5}),
    req("T18 Criar produto como cliente (403)", "POST", "/produtos", token="tokenCliente", status=403,
        corpo={"nome": "Teste", "preco_base": 10}),
])

auditoria = pasta("5 - Auditoria", [
    req("T19 Ação sensível gera registro de auditoria", "GET", "/auditoria?acao=CRIAR_PRODUTO", token="tokenGerente",
        testes=['pm.test("Há registro de criação de produto", function () { const j = pm.response.json(); pm.expect(j.length).to.be.above(0); pm.expect(j[0].acao).to.eql("CRIAR_PRODUTO"); });']),
    req("T20 Auditoria como cliente (403)", "GET", "/auditoria", token="tokenCliente", status=403),
])

colecao = {
    "info": {
        "name": "API Rede de Restaurantes",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "variable": [
        {"key": "baseUrl", "value": "http://127.0.0.1:8000"},
        {"key": "tokenGerente", "value": ""},
        {"key": "tokenCliente", "value": ""},
        {"key": "produtoId", "value": ""},
    ],
    "item": [auth, produtos, estoque, erros, auditoria],
}

with open("postman/Rede_Restaurantes.postman_collection.json", "w", encoding="utf-8") as f:
    json.dump(colecao, f, ensure_ascii=False, indent=2)

print("Coleção gerada em postman/Rede_Restaurantes.postman_collection.json")