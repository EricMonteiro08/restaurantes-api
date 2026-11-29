from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import Enum, ForeignKey, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.enums import (
    CanalPedido,
    PerfilUsuario,
    StatusPagamento,
    StatusPedido,
    TipoMovimentoEstoque,
    TipoMovimentoPontos,
)
from app.infrastructure.database import Base


def agora() -> datetime:
    return datetime.now(timezone.utc)


class Unidade(Base):
    __tablename__ = "unidade"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    cidade: Mapped[Optional[str]] = mapped_column(String(100))
    endereco: Mapped[Optional[str]] = mapped_column(String(200))
    ativa: Mapped[bool] = mapped_column(default=True)


class Usuario(Base):
    __tablename__ = "usuario"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(150), unique=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    perfil: Mapped[PerfilUsuario] = mapped_column(Enum(PerfilUsuario))
    unidade_id: Mapped[Optional[int]] = mapped_column(ForeignKey("unidade.id"))
    ativo: Mapped[bool] = mapped_column(default=True)
    criado_em: Mapped[datetime] = mapped_column(default=agora)


class Consentimento(Base):
    __tablename__ = "consentimento"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    finalidade: Mapped[str] = mapped_column(String(50))
    aceito: Mapped[bool]
    registrado_em: Mapped[datetime] = mapped_column(default=agora)


class Produto(Base):
    __tablename__ = "produto"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))
    descricao: Mapped[Optional[str]] = mapped_column(String(255))
    preco_base: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    ativo: Mapped[bool] = mapped_column(default=True)


class CardapioUnidade(Base):
    __tablename__ = "cardapio_unidade"
    __table_args__ = (UniqueConstraint("unidade_id", "produto_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    unidade_id: Mapped[int] = mapped_column(ForeignKey("unidade.id"))
    produto_id: Mapped[int] = mapped_column(ForeignKey("produto.id"))
    preco: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    disponivel: Mapped[bool] = mapped_column(default=True)


class Estoque(Base):
    __tablename__ = "estoque"
    __table_args__ = (UniqueConstraint("unidade_id", "produto_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    unidade_id: Mapped[int] = mapped_column(ForeignKey("unidade.id"))
    produto_id: Mapped[int] = mapped_column(ForeignKey("produto.id"))
    quantidade: Mapped[int] = mapped_column(default=0)


class Pedido(Base):
    __tablename__ = "pedido"

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[Optional[int]] = mapped_column(ForeignKey("usuario.id"))
    unidade_id: Mapped[int] = mapped_column(ForeignKey("unidade.id"))
    canal_pedido: Mapped[CanalPedido] = mapped_column(Enum(CanalPedido))
    status: Mapped[StatusPedido] = mapped_column(
        Enum(StatusPedido), default=StatusPedido.AGUARDANDO_PAGAMENTO
    )
    valor_total: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    criado_em: Mapped[datetime] = mapped_column(default=agora)
    atualizado_em: Mapped[datetime] = mapped_column(default=agora, onupdate=agora)

    itens: Mapped[list["ItemPedido"]] = relationship(
        back_populates="pedido", cascade="all, delete-orphan"
    )
    pagamentos: Mapped[list["Pagamento"]] = relationship(back_populates="pedido")


class ItemPedido(Base):
    __tablename__ = "item_pedido"

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedido.id"))
    produto_id: Mapped[int] = mapped_column(ForeignKey("produto.id"))
    quantidade: Mapped[int]
    preco_unitario: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    pedido: Mapped["Pedido"] = relationship(back_populates="itens")


class MovimentoEstoque(Base):
    __tablename__ = "movimento_estoque"

    id: Mapped[int] = mapped_column(primary_key=True)
    estoque_id: Mapped[int] = mapped_column(ForeignKey("estoque.id"))
    tipo: Mapped[TipoMovimentoEstoque] = mapped_column(Enum(TipoMovimentoEstoque))
    quantidade: Mapped[int]
    motivo: Mapped[Optional[str]] = mapped_column(String(100))
    pedido_id: Mapped[Optional[int]] = mapped_column(ForeignKey("pedido.id"))
    criado_em: Mapped[datetime] = mapped_column(default=agora)


class Pagamento(Base):
    __tablename__ = "pagamento"

    id: Mapped[int] = mapped_column(primary_key=True)
    pedido_id: Mapped[int] = mapped_column(ForeignKey("pedido.id"))
    forma_pagamento: Mapped[str] = mapped_column(String(30))
    status: Mapped[StatusPagamento] = mapped_column(Enum(StatusPagamento))
    valor: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    idempotency_key: Mapped[Optional[str]] = mapped_column(String(100), unique=True)
    resposta_gateway: Mapped[Optional[str]] = mapped_column(Text)
    criado_em: Mapped[datetime] = mapped_column(default=agora)

    pedido: Mapped["Pedido"] = relationship(back_populates="pagamentos")


class FidelidadeMovimento(Base):
    __tablename__ = "fidelidade_movimento"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.id"))
    pedido_id: Mapped[Optional[int]] = mapped_column(ForeignKey("pedido.id"))
    tipo: Mapped[TipoMovimentoPontos] = mapped_column(Enum(TipoMovimentoPontos))
    pontos: Mapped[int]
    criado_em: Mapped[datetime] = mapped_column(default=agora)


class AuditoriaLog(Base):
    __tablename__ = "auditoria_log"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[Optional[int]] = mapped_column(ForeignKey("usuario.id"))
    acao: Mapped[str] = mapped_column(String(100))
    entidade: Mapped[str] = mapped_column(String(50))
    entidade_id: Mapped[Optional[int]]
    detalhes: Mapped[Optional[str]] = mapped_column(Text)
    criado_em: Mapped[datetime] = mapped_column(default=agora)