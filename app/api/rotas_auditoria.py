from datetime import datetime

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.dependencias import exigir_perfis
from app.domain.enums import PerfilUsuario
from app.infrastructure.database import get_db
from app.infrastructure.models import AuditoriaLog, Usuario

router_auditoria = APIRouter(prefix="/auditoria", tags=["Auditoria"])


class AuditoriaSaida(BaseModel):
    id: int
    usuario_id: int | None
    acao: str
    entidade: str
    entidade_id: int | None
    detalhes: str | None
    criado_em: datetime

    model_config = {"from_attributes": True}


@router_auditoria.get("", response_model=list[AuditoriaSaida])
def listar_auditoria(
    acao: str | None = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: Usuario = Depends(exigir_perfis(PerfilUsuario.GERENTE)),
):
    consulta = db.query(AuditoriaLog)
    if acao:
        consulta = consulta.filter(AuditoriaLog.acao == acao)
    return consulta.order_by(AuditoriaLog.id.desc()).offset((page - 1) * limit).limit(limit).all()