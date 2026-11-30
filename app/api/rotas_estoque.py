from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencias import exigir_perfis, usuario_atual
from app.api.erros import ErroNegocio
from app.api.schemas_estoque import (
    EstoqueSaida,
    MovimentoEntrada,
    ProdutoEntrada,
    ProdutoSaida,
    UnidadeSaida,
)
from app.domain.enums import PerfilUsuario, TipoMovimentoEstoque
from app.infrastructure.database import get_db
from app.infrastructure.models import (
    AuditoriaLog,
    Estoque,
    MovimentoEstoque,
    Produto,
    Unidade,
    Usuario,
)

router_unidades = APIRouter(prefix="/unidades", tags=["Unidades"])
router_produtos = APIRouter(prefix="/produtos", tags=["Produtos"])
router_estoque = APIRouter(prefix="/estoque", tags=["Estoque"])

SO_GERENTE = exigir_perfis(PerfilUsuario.GERENTE)


@router_unidades.get("", response_model=list[UnidadeSaida])
def listar_unidades(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: Usuario = Depends(usuario_atual),
):
    return db.query(Unidade).offset((page - 1) * limit).limit(limit).all()


@router_produtos.post("", response_model=ProdutoSaida, status_code=201)
def criar_produto(
    dados: ProdutoEntrada,
    db: Session = Depends(get_db),
    gerente: Usuario = Depends(SO_GERENTE),
):
    produto = Produto(**dados.model_dump())
    db.add(produto)
    db.flush()
    db.add(AuditoriaLog(usuario_id=gerente.id, acao="CRIAR_PRODUTO", entidade="produto", entidade_id=produto.id))
    db.commit()
    db.refresh(produto)
    return produto


@router_produtos.get("", response_model=list[ProdutoSaida])
def listar_produtos(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: Usuario = Depends(usuario_atual),
):
    return db.query(Produto).offset((page - 1) * limit).limit(limit).all()


@router_produtos.get("/{produto_id}", response_model=ProdutoSaida)
def buscar_produto(
    produto_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(usuario_atual),
):
    produto = db.get(Produto, produto_id)
    if produto is None:
        raise ErroNegocio(404, "PRODUTO_NAO_ENCONTRADO", "Produto não encontrado")
    return produto


@router_produtos.put("/{produto_id}", response_model=ProdutoSaida)
def atualizar_produto(
    produto_id: int,
    dados: ProdutoEntrada,
    db: Session = Depends(get_db),
    gerente: Usuario = Depends(SO_GERENTE),
):
    produto = db.get(Produto, produto_id)
    if produto is None:
        raise ErroNegocio(404, "PRODUTO_NAO_ENCONTRADO", "Produto não encontrado")
    produto.nome = dados.nome
    produto.descricao = dados.descricao
    produto.preco_base = dados.preco_base
    db.add(AuditoriaLog(usuario_id=gerente.id, acao="ATUALIZAR_PRODUTO", entidade="produto", entidade_id=produto.id))
    db.commit()
    db.refresh(produto)
    return produto


@router_estoque.post("/movimentos", response_model=EstoqueSaida, status_code=201)
def movimentar_estoque(
    dados: MovimentoEntrada,
    db: Session = Depends(get_db),
    gerente: Usuario = Depends(SO_GERENTE),
):
    if db.get(Unidade, dados.unidade_id) is None:
        raise ErroNegocio(404, "UNIDADE_NAO_ENCONTRADA", "Unidade não encontrada")
    if db.get(Produto, dados.produto_id) is None:
        raise ErroNegocio(404, "PRODUTO_NAO_ENCONTRADO", "Produto não encontrado")

    estoque = (
        db.query(Estoque)
        .filter(Estoque.unidade_id == dados.unidade_id, Estoque.produto_id == dados.produto_id)
        .first()
    )
    if estoque is None:
        estoque = Estoque(unidade_id=dados.unidade_id, produto_id=dados.produto_id, quantidade=0)
        db.add(estoque)
        db.flush()

    if dados.tipo == TipoMovimentoEstoque.SAIDA:
        if estoque.quantidade < dados.quantidade:
            raise ErroNegocio(
                409,
                "ESTOQUE_INSUFICIENTE",
                "Estoque insuficiente para a saída solicitada",
                {"saldo_atual": estoque.quantidade, "solicitado": dados.quantidade},
            )
        estoque.quantidade -= dados.quantidade
    else:
        estoque.quantidade += dados.quantidade

    db.add(MovimentoEstoque(estoque_id=estoque.id, tipo=dados.tipo, quantidade=dados.quantidade, motivo=dados.motivo))
    db.add(
        AuditoriaLog(
            usuario_id=gerente.id,
            acao=f"MOVIMENTO_ESTOQUE_{dados.tipo.value}",
            entidade="estoque",
            entidade_id=estoque.id,
            detalhes=f"quantidade={dados.quantidade}",
        )
    )
    db.commit()
    db.refresh(estoque)
    return estoque


@router_estoque.get("/unidades/{unidade_id}", response_model=list[EstoqueSaida])
def saldo_por_unidade(
    unidade_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: Usuario = Depends(usuario_atual),
):
    if db.get(Unidade, unidade_id) is None:
        raise ErroNegocio(404, "UNIDADE_NAO_ENCONTRADA", "Unidade não encontrada")
    return (
        db.query(Estoque)
        .filter(Estoque.unidade_id == unidade_id)
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )