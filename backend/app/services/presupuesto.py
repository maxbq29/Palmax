"""Cálculo de presupuesto: presupuestado, requisitado, comprometido, ejercido y disponible.

Todos los montos en moneda base y sin impuestos (subtotal).
* Requisitado: partidas de requisiciones vigentes aún no convertidas en OC.
* Comprometido: partidas de OC vigentes aún no recibidas.
* Ejercido: entradas (almacén y servicio) registradas.
"""
from collections import defaultdict
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import models as m
from ..errors import ErrorNegocio
from .comun import estatus_id, parametro, redondear

CONCEPTOS = ("presupuesto", "requisitado", "comprometido", "ejercido")


def _meses(anio: int, mes: int | None, periodo: str) -> tuple[int, int]:
    if mes is None or periodo == "ANUAL":
        return 1, 12
    return mes, mes


def resumen(db: Session, anio: int, mes_desde: int = 1, mes_hasta: int = 12, centro: int | None = None,
            cuenta: int | None = None, excluir_requisicion: int | None = None) -> dict[tuple[int, int], dict]:
    datos: dict[tuple[int, int], dict] = defaultdict(lambda: {k: Decimal(0) for k in CONCEPTOS})

    # Presupuesto
    q = (
        select(m.PTOMastPresupuesto.intPTOCentroCostoLink, m.PTOMastPresupuesto.intPTOCuentaContableLink,
               func.sum(m.PTODetPresupuesto.decMonto))
        .join(m.PTODetPresupuesto, m.PTODetPresupuesto.intPTOMastPresupuestoLink == m.PTOMastPresupuesto.intPTOMastPresupuestoKey)
        .where(m.PTOMastPresupuesto.intAnio == anio, m.PTOMastPresupuesto.bitActivo == True,  # noqa: E712
               m.PTODetPresupuesto.intMes.between(mes_desde, mes_hasta))
        .group_by(m.PTOMastPresupuesto.intPTOCentroCostoLink, m.PTOMastPresupuesto.intPTOCuentaContableLink)
    )
    if centro:
        q = q.where(m.PTOMastPresupuesto.intPTOCentroCostoLink == centro)
    if cuenta:
        q = q.where(m.PTOMastPresupuesto.intPTOCuentaContableLink == cuenta)
    for cc, cta, monto in db.execute(q):
        datos[(cc, cta)]["presupuesto"] += Decimal(monto or 0)

    # Requisitado
    R, RD = m.COMMastRequisicion, m.COMDetRequisicion
    vigentes_req = [estatus_id(db, "REQ", c) for c in ("PENDIENTE", "AUTORIZADA", "PARCIAL")]
    q = (
        select(R.intPTOCentroCostoLink, RD.intPTOCuentaContableLink,
               func.sum((RD.decCantidad - RD.decCantidadOrdenada) * RD.decPrecioEstimado * R.decTipoCambio))
        .select_from(R)
        .join(RD, RD.intCOMMastRequisicionLink == R.intCOMMastRequisicionKey)
        .where(R.intGENEstatusLink.in_(vigentes_req), RD.bitActivo == True,  # noqa: E712
               func.year(R.dteFecha) == anio, func.month(R.dteFecha).between(mes_desde, mes_hasta))
        .group_by(R.intPTOCentroCostoLink, RD.intPTOCuentaContableLink)
    )
    if centro:
        q = q.where(R.intPTOCentroCostoLink == centro)
    if cuenta:
        q = q.where(RD.intPTOCuentaContableLink == cuenta)
    if excluir_requisicion:
        q = q.where(R.intCOMMastRequisicionKey != excluir_requisicion)
    for cc, cta, monto in db.execute(q):
        datos[(cc, cta)]["requisitado"] += Decimal(monto or 0)

    # Comprometido
    O, OD = m.COMMastOrdenCompra, m.COMDetOrdenCompra
    vigentes_oc = [estatus_id(db, "OC", c) for c in ("PENDIENTE", "AUTORIZADA", "PARCIAL")]
    q = (
        select(OD.intPTOCentroCostoLink, OD.intPTOCuentaContableLink,
               func.sum((OD.decCantidad - OD.decCantidadRecibida) * OD.decPrecioUnitario * O.decTipoCambio))
        .select_from(O)
        .join(OD, OD.intCOMMastOrdenCompraLink == O.intCOMMastOrdenCompraKey)
        .where(O.intGENEstatusLink.in_(vigentes_oc), OD.bitActivo == True,  # noqa: E712
               func.year(O.dteFecha) == anio, func.month(O.dteFecha).between(mes_desde, mes_hasta))
        .group_by(OD.intPTOCentroCostoLink, OD.intPTOCuentaContableLink)
    )
    if centro:
        q = q.where(OD.intPTOCentroCostoLink == centro)
    if cuenta:
        q = q.where(OD.intPTOCuentaContableLink == cuenta)
    for cc, cta, monto in db.execute(q):
        datos[(cc, cta)]["comprometido"] += Decimal(monto or 0)

    # Ejercido
    E, ED = m.COMMastEntrada, m.COMDetEntrada
    q = (
        select(OD.intPTOCentroCostoLink, OD.intPTOCuentaContableLink, func.sum(ED.decSubtotal * E.decTipoCambio))
        .select_from(E)
        .join(ED, ED.intCOMMastEntradaLink == E.intCOMMastEntradaKey)
        .join(OD, OD.intCOMDetOrdenCompraKey == ED.intCOMDetOrdenCompraLink)
        .where(E.intGENEstatusLink == estatus_id(db, "ENT", "REGISTRADA"),
               func.year(E.dteFecha) == anio, func.month(E.dteFecha).between(mes_desde, mes_hasta))
        .group_by(OD.intPTOCentroCostoLink, OD.intPTOCuentaContableLink)
    )
    if centro:
        q = q.where(OD.intPTOCentroCostoLink == centro)
    if cuenta:
        q = q.where(OD.intPTOCuentaContableLink == cuenta)
    for cc, cta, monto in db.execute(q):
        datos[(cc, cta)]["ejercido"] += Decimal(monto or 0)

    for v in datos.values():
        for k in CONCEPTOS:
            v[k] = redondear(v[k])
        v["disponible"] = v["presupuesto"] - v["requisitado"] - v["comprometido"] - v["ejercido"]
    return datos


def validar(db: Session, fecha: date, necesidades: dict[tuple[int, int], Decimal],
            excluir_requisicion: int | None = None) -> list[str]:
    """Valida que el monto adicional por (centro, cuenta) quepa en el disponible.

    Devuelve advertencias; si el parámetro PTO_BLOQUEAR_EXCEDENTE = 1 lanza error.
    """
    periodo = parametro(db, "PTO_PERIODO_VALIDACION", "ANUAL").upper()
    desde, hasta = _meses(fecha.year, fecha.month, periodo)
    advertencias = []
    nombres_cc = {c.intPTOCentroCostoKey: c.vchClave for c in db.scalars(select(m.PTOCentroCosto))}
    nombres_cta = {c.intPTOCuentaContableKey: c.vchCuenta for c in db.scalars(select(m.PTOCuentaContable))}
    for (cc, cta), monto in necesidades.items():
        if monto <= 0:
            continue
        r = resumen(db, fecha.year, desde, hasta, cc, cta, excluir_requisicion).get(
            (cc, cta), {"disponible": Decimal(0), "presupuesto": Decimal(0)})
        if monto > r["disponible"]:
            advertencias.append(
                f"Presupuesto excedido en CC {nombres_cc.get(cc)} / cuenta {nombres_cta.get(cta)}: "
                f"requerido ${monto:,.2f}, disponible ${r['disponible']:,.2f} ({'año' if periodo == 'ANUAL' else 'mes'} {fecha.year})"
            )
    if advertencias and parametro(db, "PTO_BLOQUEAR_EXCEDENTE", "0") == "1":
        raise ErrorNegocio(" | ".join(advertencias))
    return advertencias
