from decimal import Decimal

from pydantic import BaseModel, Field

from app.domain.enums import TipoMovimentoEstoque


class UnidadeSaida(BaseModel):
    id: int
    nome: str
    cidade: str | None
    ativa: bool

    model_config = {"from_attributes": True}


class ProdutoEntrada(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    descricao: str | None = None
    preco_base: Decimal = Field(gt=0)


class ProdutoSaida(BaseModel):
    id: int
    nome: str
    descricao: str | None
    preco_base: Decimal
    ativo: bool

    model_config = {"from_attributes": True}


class MovimentoEntrada(BaseModel):
    unidade_id: int
    produto_id: int
    tipo: TipoMovimentoEstoque
    quantidade: int = Field(gt=0)
    motivo: str | None = None


class EstoqueSaida(BaseModel):
    unidade_id: int
    produto_id: int
    quantidade: int

    model_config = {"from_attributes": True}