"""Reglas de negocio del flujo de compras: requisición -> OC -> autorización -> entrada."""
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from .. import models as m
from ..errors import ErrorNegocio
from .comun import bitacora, estatus_clave, estatus_id, redondear

VIGENTES_OC = ("PENDIENTE", "AUTORIZADA", "PARCIAL", "COMPLETA")


def tipo_compra_clave(db: Session, tipo_id: int) -> str:
    t = db.get(m.COMTipoCompra, tipo_id)
    if t is None:
        raise ErrorNegocio("Tipo de compra no válido")
    return t.vchClave


def cambiar_estatus(db: Session, doc, documento: str, clave: str, accion: str, comentario: str | None = None):
    anterior = estatus_clave(db, doc.intGENEstatusLink)
    doc.intGENEstatusLink = estatus_id(db, documento, clave)
    key = getattr(doc, doc.__table__.primary_key.columns.values()[0].key)
    bitacora(db, documento, key, accion, anterior, clave, comentario)


# ----------------------------------------------------------------- Requisición
def recalcular_requisicion(db: Session, req_id: int):
    """Actualiza la cantidad ordenada de cada partida y el estatus (Autorizada / Parcial / Completa)."""
    req = db.get(m.COMMastRequisicion, req_id)
    vigentes = [estatus_id(db, "OC", c) for c in VIGENTES_OC]
    OD, O = m.COMDetOrdenCompra, m.COMMastOrdenCompra
    ordenado = dict(db.execute(
        select(OD.intCOMDetRequisicionLink, func.sum(OD.decCantidad))
        .join(O, O.intCOMMastOrdenCompraKey == OD.intCOMMastOrdenCompraLink)
        .join(m.COMDetRequisicion, m.COMDetRequisicion.intCOMDetRequisicionKey == OD.intCOMDetRequisicionLink)
        .where(m.COMDetRequisicion.intCOMMastRequisicionLink == req_id, O.intGENEstatusLink.in_(vigentes),
               OD.bitActivo == True)  # noqa: E712
        .group_by(OD.intCOMDetRequisicionLink)
    ).all())
    total, completo, alguno = 0, True, False
    for det in db.scalars(select(m.COMDetRequisicion).where(
            m.COMDetRequisicion.intCOMMastRequisicionLink == req_id, m.COMDetRequisicion.bitActivo == True)):  # noqa: E712
        det.decCantidadOrdenada = Decimal(ordenado.get(det.intCOMDetRequisicionKey) or 0)
        total += 1
        if det.decCantidadOrdenada > 0:
            alguno = True
        if det.decCantidadOrdenada < Decimal(det.decCantidad):
            completo = False
    actual = estatus_clave(db, req.intGENEstatusLink)
    if actual in ("AUTORIZADA", "PARCIAL", "COMPLETA"):
        nuevo = "COMPLETA" if (completo and total) else ("PARCIAL" if alguno else "AUTORIZADA")
        if nuevo != actual:
            cambiar_estatus(db, req, "REQ", nuevo, "ACTUALIZA_OC")


# ------------------------------------------------------------ Orden de compra
def calcular_partida(det: m.COMDetOrdenCompra):
    det.decSubtotal = redondear(Decimal(det.decCantidad) * Decimal(det.decPrecioUnitario))
    det.decIVA = redondear(det.decSubtotal * Decimal(det.decTasaIVA) / 100)
    det.decRetencionIVA = redondear(det.decSubtotal * Decimal(det.decTasaRetencionIVA) / 100)
    det.decRetencionISR = redondear(det.decSubtotal * Decimal(det.decTasaRetencionISR) / 100)
    det.decTotal = det.decSubtotal + det.decIVA - det.decRetencionIVA - det.decRetencionISR


def totalizar_oc(oc: m.COMMastOrdenCompra, partidas: list[m.COMDetOrdenCompra]):
    oc.decSubtotal = sum((p.decSubtotal for p in partidas), Decimal(0))
    oc.decIVA = sum((p.decIVA for p in partidas), Decimal(0))
    oc.decRetencionIVA = sum((p.decRetencionIVA for p in partidas), Decimal(0))
    oc.decRetencionISR = sum((p.decRetencionISR for p in partidas), Decimal(0))
    oc.decTotal = sum((p.decTotal for p in partidas), Decimal(0))
    oc.decTotalMonedaBase = redondear(oc.decTotal * Decimal(oc.decTipoCambio))


def generar_autorizaciones(db: Session, oc: m.COMMastOrdenCompra, centros: list[int]):
    """Genera los pasos de autorización según el monto (moneda base) y los niveles configurados."""
    db.execute(delete(m.COMDetOrdenCompraAutorizacion).where(
        m.COMDetOrdenCompraAutorizacion.intCOMMastOrdenCompraLink == oc.intCOMMastOrdenCompraKey))
    monto = Decimal(oc.decTotalMonedaBase)
    pendiente = estatus_id(db, "AUT", "PENDIENTE")
    pasos = 0
    niveles = db.scalars(select(m.COMNivelAutorizacion).where(m.COMNivelAutorizacion.bitActivo == True)  # noqa: E712
                         .order_by(m.COMNivelAutorizacion.intOrden))
    for nv in niveles:
        if monto < Decimal(nv.decMontoMinimo) or (nv.decMontoMaximo is not None and monto > Decimal(nv.decMontoMaximo)):
            continue
        for cc in (sorted(set(centros)) if nv.bitResponsableCentroCosto else [None]):
            db.add(m.COMDetOrdenCompraAutorizacion(
                intCOMMastOrdenCompraLink=oc.intCOMMastOrdenCompraKey, intCOMNivelAutorizacionLink=nv.intCOMNivelAutorizacionKey,
                intOrden=nv.intOrden, intPTOCentroCostoLink=cc, intGENEstatusLink=pendiente,
            ))
            pasos += 1
    return pasos


def pasos_actuales(db: Session, oc_id: int) -> list[m.COMDetOrdenCompraAutorizacion]:
    """Pasos pendientes del menor orden (los que se pueden autorizar ahora)."""
    A = m.COMDetOrdenCompraAutorizacion
    pendientes = db.scalars(select(A).where(
        A.intCOMMastOrdenCompraLink == oc_id, A.intGENEstatusLink == estatus_id(db, "AUT", "PENDIENTE")
    ).order_by(A.intOrden)).all()
    if not pendientes:
        return []
    menor = pendientes[0].intOrden
    return [p for p in pendientes if p.intOrden == menor]


def puede_autorizar_paso(db: Session, usuario_id: int, paso: m.COMDetOrdenCompraAutorizacion) -> bool:
    nivel = db.get(m.COMNivelAutorizacion, paso.intCOMNivelAutorizacionLink)
    if nivel.bitResponsableCentroCosto:
        cc = db.get(m.PTOCentroCosto, paso.intPTOCentroCostoLink)
        return cc is not None and cc.intSEGUsuarioResponsableLink == usuario_id
    return db.scalars(select(m.COMNivelAutorizacionUsuario).where(
        m.COMNivelAutorizacionUsuario.intCOMNivelAutorizacionLink == nivel.intCOMNivelAutorizacionKey,
        m.COMNivelAutorizacionUsuario.intSEGUsuarioLink == usuario_id,
        m.COMNivelAutorizacionUsuario.bitActivo == True,  # noqa: E712
    )).first() is not None


def pasos_del_usuario(db: Session, oc_id: int, usuario_id: int):
    return [p for p in pasos_actuales(db, oc_id) if puede_autorizar_paso(db, usuario_id, p)]


def autorizar_oc(db: Session, oc: m.COMMastOrdenCompra, usuario_id: int, comentario: str | None):
    if estatus_clave(db, oc.intGENEstatusLink) != "PENDIENTE":
        raise ErrorNegocio("Solo se pueden autorizar órdenes de compra en estatus Pendiente")
    mios = pasos_del_usuario(db, oc.intCOMMastOrdenCompraKey, usuario_id)
    if not mios:
        raise ErrorNegocio("No tiene autorizaciones pendientes en esta orden de compra (o aún no es su turno)")
    autorizada = estatus_id(db, "AUT", "AUTORIZADA")
    for p in mios:
        p.intGENEstatusLink = autorizada
        p.intSEGUsuarioAutorizaLink = usuario_id
        p.dtmFechaAutoriza = datetime.now()
        p.vchComentario = comentario
        nivel = db.get(m.COMNivelAutorizacion, p.intCOMNivelAutorizacionLink)
        bitacora(db, "OC", oc.intCOMMastOrdenCompraKey, "AUTORIZA_NIVEL", None, None, f"{nivel.vchNombre}. {comentario or ''}")
    db.flush()
    if not pasos_actuales(db, oc.intCOMMastOrdenCompraKey):
        cambiar_estatus(db, oc, "OC", "AUTORIZADA", "AUTORIZA", comentario)


def rechazar_oc(db: Session, oc: m.COMMastOrdenCompra, usuario_id: int, motivo: str):
    if not motivo:
        raise ErrorNegocio("Indique el motivo del rechazo")
    if estatus_clave(db, oc.intGENEstatusLink) != "PENDIENTE":
        raise ErrorNegocio("Solo se pueden rechazar órdenes de compra en estatus Pendiente")
    mios = pasos_del_usuario(db, oc.intCOMMastOrdenCompraKey, usuario_id)
    if not mios:
        raise ErrorNegocio("No tiene autorizaciones pendientes en esta orden de compra (o aún no es su turno)")
    for p in mios:
        p.intGENEstatusLink = estatus_id(db, "AUT", "RECHAZADA")
        p.intSEGUsuarioAutorizaLink = usuario_id
        p.dtmFechaAutoriza = datetime.now()
        p.vchComentario = motivo
    oc.vchMotivoRechazo = motivo
    cambiar_estatus(db, oc, "OC", "RECHAZADA", "RECHAZA", motivo)
    db.flush()
    for req_id in requisiciones_de_oc(db, oc.intCOMMastOrdenCompraKey):
        recalcular_requisicion(db, req_id)


def requisiciones_de_oc(db: Session, oc_id: int) -> set[int]:
    return set(db.scalars(
        select(m.COMDetRequisicion.intCOMMastRequisicionLink)
        .join(m.COMDetOrdenCompra, m.COMDetOrdenCompra.intCOMDetRequisicionLink == m.COMDetRequisicion.intCOMDetRequisicionKey)
        .where(m.COMDetOrdenCompra.intCOMMastOrdenCompraLink == oc_id)
    ).all())


def recalcular_oc_recepcion(db: Session, oc: m.COMMastOrdenCompra):
    """Actualiza estatus de la OC según lo recibido: Autorizada / Parcial / Completa."""
    actual = estatus_clave(db, oc.intGENEstatusLink)
    if actual not in ("AUTORIZADA", "PARCIAL", "COMPLETA"):
        return
    partidas = db.scalars(select(m.COMDetOrdenCompra).where(
        m.COMDetOrdenCompra.intCOMMastOrdenCompraLink == oc.intCOMMastOrdenCompraKey,
        m.COMDetOrdenCompra.bitActivo == True)).all()  # noqa: E712
    completo = all(Decimal(p.decCantidadRecibida) >= Decimal(p.decCantidad) for p in partidas)
    alguno = any(Decimal(p.decCantidadRecibida) > 0 for p in partidas)
    nuevo = "COMPLETA" if completo else ("PARCIAL" if alguno else "AUTORIZADA")
    if nuevo != actual:
        cambiar_estatus(db, oc, "OC", nuevo, "RECEPCION")


def centros_por_partida(db: Session, dets_req: list[m.COMDetRequisicion]) -> dict[int, int]:
    reqs = {r.intCOMMastRequisicionKey: r for r in db.scalars(select(m.COMMastRequisicion).where(
        m.COMMastRequisicion.intCOMMastRequisicionKey.in_({d.intCOMMastRequisicionLink for d in dets_req})))}
    return {d.intCOMDetRequisicionKey: reqs[d.intCOMMastRequisicionLink].intPTOCentroCostoLink for d in dets_req}


def necesidades_por_centro(items) -> dict[tuple[int, int], Decimal]:
    acc: dict[tuple[int, int], Decimal] = defaultdict(Decimal)
    for cc, cta, monto in items:
        acc[(cc, cta)] += Decimal(monto)
    return acc


def hoy() -> date:
    return date.today()
