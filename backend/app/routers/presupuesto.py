from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import models as m
from ..database import get_db
from ..deps import requiere
from ..errors import ErrorNegocio, no_encontrado
from ..services import presupuesto as svc
from ..services.comun import nombres

router = APIRouter(prefix="/api/presupuesto", tags=["Presupuesto"])
V = "PTO_PRESUPUESTO"


class PresupuestoIn(BaseModel):
    intAnio: int
    intPTOCentroCostoLink: int
    intPTOCuentaContableLink: int
    meses: list[Decimal] = Field(min_length=12, max_length=12)
    vchComentario: str | None = None


def _dict(db: Session, p: m.PTOMastPresupuesto, ccs: dict, ctas: dict) -> dict:
    d = p.to_dict()
    dets = {x.intMes: x.decMonto for x in db.scalars(select(m.PTODetPresupuesto).where(
        m.PTODetPresupuesto.intPTOMastPresupuestoLink == p.intPTOMastPresupuestoKey))}
    d["meses"] = [dets.get(i, Decimal(0)) for i in range(1, 13)]
    d["intPTOCentroCostoLink__label"] = ccs.get(p.intPTOCentroCostoLink)
    d["intPTOCuentaContableLink__label"] = ctas.get(p.intPTOCuentaContableLink)
    return d


def _etiquetas(db):
    return (nombres(db, m.PTOCentroCosto, lambda o: f"{o.vchClave} - {o.vchNombre}"),
            nombres(db, m.PTOCuentaContable, lambda o: f"{o.vchCuenta} - {o.vchNombre}"))


@router.get("")
def listar(anio: int | None = None, centro: int | None = None, db: Session = Depends(get_db), _u=Depends(requiere(V))):
    q = select(m.PTOMastPresupuesto).where(
        m.PTOMastPresupuesto.intAnio == (anio or date.today().year), m.PTOMastPresupuesto.bitActivo == True)  # noqa: E712
    if centro:
        q = q.where(m.PTOMastPresupuesto.intPTOCentroCostoLink == centro)
    ccs, ctas = _etiquetas(db)
    filas = [_dict(db, p, ccs, ctas) for p in db.scalars(q)]
    filas.sort(key=lambda f: (f["intPTOCentroCostoLink__label"] or "", f["intPTOCuentaContableLink__label"] or ""))
    return filas


@router.get("/disponible")
def disponible(anio: int | None = None, mes: int | None = None, centro: int | None = None, cuenta: int | None = None,
               db: Session = Depends(get_db), _u=Depends(requiere("PTO_DISPONIBLE"))):
    anio = anio or date.today().year
    datos = svc.resumen(db, anio, mes or 1, mes or 12, centro, cuenta)
    ccs, ctas = _etiquetas(db)
    filas = [{"intPTOCentroCostoLink": cc, "intPTOCuentaContableLink": cta, "centro": ccs.get(cc), "cuenta": ctas.get(cta), **v}
             for (cc, cta), v in datos.items()]
    filas.sort(key=lambda f: (f["centro"] or "", f["cuenta"] or ""))
    return filas


@router.get("/{id}")
def obtener(id: int, db: Session = Depends(get_db), _u=Depends(requiere(V))):
    p = db.get(m.PTOMastPresupuesto, id)
    if p is None:
        raise no_encontrado("Presupuesto")
    return _dict(db, p, *_etiquetas(db))


def _guardar(db: Session, p: m.PTOMastPresupuesto, datos: PresupuestoIn, nuevo: bool):
    cta = db.get(m.PTOCuentaContable, datos.intPTOCuentaContableLink)
    if cta is None or not cta.bitAfectable:
        raise ErrorNegocio("La cuenta contable debe ser afectable")
    if any(x < 0 for x in datos.meses):
        raise ErrorNegocio("Los montos no pueden ser negativos")
    p.intAnio, p.intPTOCentroCostoLink = datos.intAnio, datos.intPTOCentroCostoLink
    p.intPTOCuentaContableLink, p.vchComentario = datos.intPTOCuentaContableLink, datos.vchComentario
    p.decMontoAnual = sum(datos.meses, Decimal(0))
    if nuevo:
        db.add(p)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise ErrorNegocio("Ya existe presupuesto para ese año, centro de costos y cuenta")
    actuales = {x.intMes: x for x in db.scalars(select(m.PTODetPresupuesto).where(
        m.PTODetPresupuesto.intPTOMastPresupuestoLink == p.intPTOMastPresupuestoKey))}
    for i, monto in enumerate(datos.meses, start=1):
        if i in actuales:
            actuales[i].decMonto = monto
        else:
            db.add(m.PTODetPresupuesto(intPTOMastPresupuestoLink=p.intPTOMastPresupuestoKey, intMes=i, decMonto=monto))
    db.commit()
    return {"id": p.intPTOMastPresupuestoKey}


@router.post("")
def crear(datos: PresupuestoIn, db: Session = Depends(get_db), _u=Depends(requiere(V, "ALTA"))):
    return _guardar(db, m.PTOMastPresupuesto(), datos, True)


@router.put("/{id}")
def modificar(id: int, datos: PresupuestoIn, db: Session = Depends(get_db), _u=Depends(requiere(V, "MODIFICAR"))):
    p = db.get(m.PTOMastPresupuesto, id)
    if p is None:
        raise no_encontrado("Presupuesto")
    return _guardar(db, p, datos, False)


@router.delete("/{id}")
def baja(id: int, db: Session = Depends(get_db), _u=Depends(requiere(V, "BAJA"))):
    p = db.get(m.PTOMastPresupuesto, id)
    if p is None:
        raise no_encontrado("Presupuesto")
    p.bitActivo = False
    db.commit()
    return {"ok": True}
