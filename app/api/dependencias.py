from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.api.erros import ErroNegocio
from app.core.security import decodificar_token
from app.infrastructure.database import get_db
from app.infrastructure.models import Usuario

bearer = HTTPBearer(auto_error=False)


def usuario_atual(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> Usuario:
    if cred is None:
        raise ErroNegocio(401, "NAO_AUTENTICADO", "Token não informado")
    try:
        dados = decodificar_token(cred.credentials)
    except JWTError:
        raise ErroNegocio(401, "TOKEN_INVALIDO", "Token inválido ou expirado")

    usuario = db.get(Usuario, int(dados["sub"]))
    if usuario is None or not usuario.ativo:
        raise ErroNegocio(401, "TOKEN_INVALIDO", "Usuario não encontrado ou inativo")
    return usuario

def exigir_perfis(*perfis):
    """Cria uma dependência que só deixa passar os perfis informados."""

    def verificador(usuario: Usuario = Depends(usuario_atual)) -> Usuario:
        if usuario.perfil not in perfis:
            raise ErroNegocio(403, "SEM_PERMISSAO", "Perfil sem permissão para esta operação")
        return usuario

    return verificador