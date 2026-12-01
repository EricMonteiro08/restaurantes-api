# API Rede de Restaurantes (Back-end)

Back-end em Python (FastAPI + SQLAlchemy + SQLite) para uma rede de restaurantes
com matriz e várias unidades. Fluxo crítico entregue: **Fluxo B (Estoque por unidade)**:
cadastrar/consultar produto, movimentar estoque (entrada/saída) e consultar saldo por unidade.

- Repositório: https://github.com/EricMonteiro08/restaurantes-api
- Swagger (local): http://127.0.0.1:8000/docs
- Coleção Postman: `postman/Rede_Restaurantes.postman_collection.json`

## Requisitos
- Python 3.10 ou superior (testado com Python 3.14)
- Git
- Banco: SQLite (arquivo local, não precisa instalar nada)

## Como rodar
```bash
git clone https://github.com/EricMonteiro08/restaurantes-api.git
cd restaurantes-api
python -m venv venv
source venv/Scripts/activate     # Windows (Git Bash). No PowerShell: venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed.py                   # cria o banco e os dados de teste
uvicorn app.main:app --reload
```

Atenção: `python seed.py` **apaga e recria** o banco. Use apenas no setup inicial ou para resetar os dados.

## Variáveis de ambiente
Opcional. Veja `.env.example`. Se `SECRET_KEY` não for definida, a API usa uma chave de
desenvolvimento. Para definir:
```bash
export SECRET_KEY="minha-chave-secreta"
```

## Documentação da API
Com o servidor rodando: http://127.0.0.1:8000/docs (Swagger/OpenAPI)

## Usuários de teste (criados pelo seed)
Senha de todos: `Senha@123`

| Perfil | E-mail |
|---|---|
| GERENTE | gerente@rede.com |
| ATENDENTE | atendente@rede.com |
| COZINHA | cozinha@rede.com |
| CLIENTE | cliente@rede.com |

## Endpoints implementados
| Recurso | Rotas |
|---|---|
| Auth | `POST /auth/login` |
| Usuários | `POST /usuarios`, `GET /usuarios/me`, `GET /usuarios` (GERENTE) |
| Unidades | `GET /unidades` |
| Produtos | `POST /produtos` (GERENTE), `GET /produtos`, `GET /produtos/{id}`, `PUT /produtos/{id}` (GERENTE) |
| Estoque | `POST /estoque/movimentos` (GERENTE), `GET /estoque/unidades/{id}` |
| Auditoria | `GET /auditoria` (GERENTE) |

Erros seguem um padrão único: `timestamp`, `status`, `codigo`, `mensagem`, `detalhes`.

## Como rodar os testes (Postman)
1. Rode o seed e deixe a API ligada.
2. No Postman: **Import** e selecione `postman/Rede_Restaurantes.postman_collection.json`.
3. Clique com o botão direito na coleção → **Run collection** → **Run**.
4. Resultado esperado: 40 verificações aprovadas (20 requisições, T01 a T20).

Se rodar a coleção várias vezes e algum teste de estoque falhar, rode `python seed.py` de novo (com a API parada) para resetar.

## Estrutura do projeto
```
app/
  domain/          enums e regras de domínio
  application/     casos de uso (planejado)
  infrastructure/  banco, models
  api/             rotas, schemas, erros, dependências
  core/            segurança (hash de senha, JWT)
docs/              DER, diagramas, requisitos e evidências
postman/           coleção de testes
seed.py            dados iniciais
```

## Escopo
Implementado: autenticação JWT com perfis, produtos, unidades, estoque por unidade,
auditoria básica e erro padronizado. Planejado (documentado no PDF): fluxo Pedido →
Pagamento mock → Status, fidelidade e promoções.