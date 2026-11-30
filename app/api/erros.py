from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class ErroNegocio(Exception):
    """Erro de regra de negócio, com o status HTTP que a API deve devolver."""

    def __init__(self, status: int, codigo: str, mensagem: str, detalhes=None):
        self.status = status
        self.codigo = codigo
        self.mensagem = mensagem
        self.detalhes = detalhes


def resposta_erro(status: int, codigo: str, mensagem: str, detalhes=None):
    return JSONResponse(
        status_code=status,
        content={
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": status,
            "codigo": codigo,
            "mensagem": mensagem,
            "detalhes": detalhes,
        },
    )


def registrar_handlers(app: FastAPI):
    @app.exception_handler(ErroNegocio)
    async def handler_negocio(request: Request, exc: ErroNegocio):
        return resposta_erro(exc.status, exc.codigo, exc.mensagem, exc.detalhes)

    @app.exception_handler(StarletteHTTPException)
    async def handler_http(request: Request, exc: StarletteHTTPException):
        return resposta_erro(exc.status_code, "ERRO_HTTP", str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def handler_validacao(request: Request, exc: RequestValidationError):
        detalhes = [
            {
                "campo": ".".join(str(parte) for parte in erro["loc"] if parte != "body"),
                "erro": erro["msg"],
            }
            for erro in exc.errors()
        ]
        return resposta_erro(422, "VALIDACAO", "Dados inválidos", detalhes)