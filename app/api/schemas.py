from pydantic import BaseModel, EmailStr, Field

from app.domain.enums import PerfilUsuario


class LoginEntrada(BaseModel):
    email: EmailStr
    senha: str = Field(min_length=1)


class TokenSaida(BaseModel):
    accessToken: str
    tokenType: str = "bearer"


class UsuarioCadastro(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    email: EmailStr
    senha: str = Field(min_length=8, max_length=72)
    aceitaFidelidade: bool = False


class UsuarioSaida(BaseModel):
    id: int
    nome: str
    email: EmailStr
    perfil: PerfilUsuario

    model_config = {"from_attributes": True}