from fastapi import FastAPI
from app.api.rotas_estoque import router_estoque, router_produtos, router_unidades
from app.api.erros import registrar_handlers
from app.api.rotas_auth import router_auth, router_usuarios
from app.infrastructure import models # noqa: F401 (registra as tabelas)
from app.infrastructure.database import Base, engine
from app.api.rotas_auditoria import router_auditoria

Base.metadata.create_all(bind=engine)

app = FastAPI(title="API Rede de Restaurantes", version="0.1.0")
registrar_handlers(app)
app.include_router(router_auth)
app.include_router(router_usuarios)
app.include_router(router_unidades)
app.include_router(router_produtos)
app.include_router(router_estoque)
app.include_router(router_auditoria)

@app.get("/", tags=["Status"])
def raiz():
    return {"mensagem": "API funcionando"}