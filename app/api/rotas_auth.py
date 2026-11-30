from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencias import exigir_perfis, usuario_atual
from app.api.erros import ErroNegocio
from app.api.schemas import LoginEntrada, TokenSaida, UsuarioCadastro, UsuarioSaida
from app.core.security import criar_token, gerar_hash, verificar_senha
from app.domain.enums import PerfilUsuario
from app.infrastructure.database import get_db
from app.infrastructure.models import Consentimento, Usuario

router_auth = APIRouter(prefix="/auth", tags=["Auth"])
router_usuarios = APIRouter(prefix="/usuarios", tags=["Usuários"])

@router_auth.post("/login", response_model=TokenSaida)
def login(dados: LoginEntrada, db: Session = Depends(get_db)):
    usuario = db.query(Usuario).filter(Usuario.email == dados.email).first()
    if usuario is None or not verificar_senha(dados.senha, usuario.senha_hash):
        raise ErroNegocio(401, "CREDENCIAIS_INVALIDAS", "E-mail ou senha incorretos")
    return TokenSaida(accessToken=criar_token(usuario.id, usuario.perfil.value))


@router_usuarios.post("", response_model=UsuarioSaida, status_code=201)
def cadastrar(dados: UsuarioCadastro, db: Session = Depends(get_db)):
    if db.query(Usuario).filter(Usuario.email == dados.email).first():
        raise ErroNegocio(409, "EMAIL_JA_CADASTRADO", "Já existe um usuário com este e-mail")

    usuario = Usuario(
        nome=dados.nome,
        email=dados.email,
        senha_hash=gerar_hash(dados.senha),
        perfil=PerfilUsuario.CLIENTE,
    )
    db.add(usuario)
    db.flush()
    db.add(
        Consentimento(
            usuario_id=usuario.id,
            finalidade="FIDELIDADE",
            aceito=dados.aceitaFidelidade,
        )
    )
    db.commit()
    db.refresh(usuario)
    return usuario


@router_usuarios.get("/me", response_model=UsuarioSaida)
def meu_perfil(usuario: Usuario = Depends(usuario_atual)):
    return usuario


@router_usuarios.get("", response_model=list[UsuarioSaida])
def listar_usuarios(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: Usuario = Depends(exigir_perfis(PerfilUsuario.GERENTE)),
):
    return db.query(Usuario).offset((page - 1) * limit).limit(limit).all()