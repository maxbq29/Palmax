"""Servicios comunes: folios, estatus, parámetros, tipo de cambio y bitácora."""
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models as m
from ..errors import ErrorNegocio

DOS = Decimal("0.01")


def redondear(valor, decimales: str = "0.01") -> Decimal:
    return Decimal(valor or 0).quantize(Decimal(decimales), rounding=ROUND_HALF_UP)


def siguiente_folio(db: Session, documento: str) -> str:
    folio = db.scalars(
        select(m.GENFolio).where(m.GENFolio.vchDocumento == documento).with_for_update()
    ).one_or_none()
    if folio is None:
        raise ErrorNegocio(f"No existe configuración de folio para el documento {documento}")
    folio.intConsecutivo += 1
    db.flush()
    return f"{folio.vchPrefijo}{str(folio.intConsecutivo).zfill(folio.intLongitud)}"


_cache_estatus: dict[tuple[str, str], int] = {}


def estatus_id(db: Session, documento: str, clave: str) -> int:
    llave = (documento, clave)
    if llave not in _cache_estatus:
        e = db.scalars(
            select(m.GENEstatus).where(m.GENEstatus.vchDocumento == documento, m.GENEstatus.vchClave == clave)
        ).one_or_none()
        if e is None:
            raise ErrorNegocio(f"No existe el estatus {clave} para {documento}")
        _cache_estatus[llave] = e.intGENEstatusKey
    return _cache_estatus[llave]


def estatus_clave(db: Session, estatus_key: int) -> str:
    e = db.get(m.GENEstatus, estatus_key)
    return e.vchClave if e else ""


def estatus_mapa(db: Session, documento: str) -> dict[int, dict]:
    return {
        e.intGENEstatusKey: {"clave": e.vchClave, "nombre": e.vchNombre, "color": e.vchColor}
        for e in db.scalars(select(m.GENEstatus).where(m.GENEstatus.vchDocumento == documento))
    }


def parametro(db: Session, clave: str, defecto: str = "") -> str:
    p = db.scalars(select(m.GENParametro).where(m.GENParametro.vchClave == clave)).one_or_none()
    return p.vchValor if p and p.bitActivo else defecto


def moneda_base(db: Session) -> m.GENMoneda:
    mon = db.scalars(select(m.GENMoneda).where(m.GENMoneda.bitMonedaBase == True)).first()  # noqa: E712
    if mon is None:
        raise ErrorNegocio("No hay una moneda base configurada")
    return mon


def tipo_cambio(db: Session, moneda_id: int, fecha: date | None = None) -> Decimal:
    """Tipo de cambio vigente a la fecha (último publicado en o antes de la fecha)."""
    mon = db.get(m.GENMoneda, moneda_id)
    if mon is None:
        raise ErrorNegocio("Moneda no válida")
    if mon.bitMonedaBase:
        return Decimal(1)
    fecha = fecha or date.today()
    tc = db.scalars(
        select(m.GENTipoCambio)
        .where(
            m.GENTipoCambio.intGENMonedaLink == moneda_id,
            m.GENTipoCambio.dteFecha <= fecha,
            m.GENTipoCambio.bitActivo == True,  # noqa: E712
        )
        .order_by(m.GENTipoCambio.dteFecha.desc())
    ).first()
    if tc is None:
        raise ErrorNegocio(f"No hay tipo de cambio registrado para {mon.vchClave} al {fecha:%d/%m/%Y}")
    return Decimal(tc.decTipoCambio)


def bitacora(db: Session, documento: str, key: int, accion: str, anterior: str | None = None,
             nuevo: str | None = None, comentario: str | None = None):
    db.add(m.GENBitacora(
        vchDocumento=documento, intDocumentoLink=key, vchAccion=accion, vchEstatusAnterior=anterior,
        vchEstatusNuevo=nuevo, vchComentario=(comentario or None) and comentario[:1000],
        intSEGUsuarioLink=db.info.get("usuario_id"), dtmFecha=datetime.now(),
    ))


def historial(db: Session, documento: str, key: int) -> list[dict]:
    usuarios = {u.intSEGUsuarioKey: u.vchNombre for u in db.scalars(select(m.SEGUsuario))}
    filas = db.scalars(
        select(m.GENBitacora)
        .where(m.GENBitacora.vchDocumento == documento, m.GENBitacora.intDocumentoLink == key)
        .order_by(m.GENBitacora.bigGENBitacoraKey)
    )
    return [{**f.to_dict(), "usuario": usuarios.get(f.intSEGUsuarioLink, "")} for f in filas]


def nombres(db: Session, modelo, etiqueta=lambda o: o.vchNombre) -> dict[int, str]:
    pk = modelo.__table__.primary_key.columns.values()[0].key
    return {getattr(o, pk): etiqueta(o) for o in db.scalars(select(modelo))}
