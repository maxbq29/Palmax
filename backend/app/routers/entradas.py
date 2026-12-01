from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models as m
from ..database import get_db
from ..deps import UsuarioSesion, usuario_sesion, validar
from ..errors import ErrorNegocio, no_encontrado
from ..services import compras as svc
from ..services import inventario
from ..services.comun import bitacora, estatus_clave, estatus_id, estatus_mapa, historial, nombres, redondear, siguiente_folio, tipo_cambio

router = APIRouter(prefix="/api/entradas", tags=["Entradas"])
VENTANA = {"MAT": "COM_ENTRADA_ALMACEN", "SER": "COM_ENTRADA_SERVICIO"}
FOLIO = {"MAT": "ENTA", "SER": "ENTS"}


class PartidaEntradaIn(BaseModel):
    intCOMDetOrdenCompraLink: int
    decCantidad: Decimal | None = None  # materiales
    decPorcentajeAvance: Decimal | None = None  # servicios


class EntradaIn(BaseModel):
    intCOMMastOrdenCompraLink: int
    dteFecha: date | None = None
    intINVAlmacenLink: int | None = None
    vchFactura: str | None = None
    vchRemision: str | None = None
    vchObservaciones: str | None = None
    partidas: list[PartidaEntradaIn]


class MotivoIn(BaseModel):
    motivo: str | None = None


def _tipo_id(db: Session, clave: str) -> int:
    t = db.scalars(select(m.COMTipoCompra).where(m.COMTipoCompra.vchClave == clave)).one()
    return t.intCOMTipoCompraKey


@router.get("")
def listar(tipo: str = "MAT", desde: date | None = None, hasta: date | None = None, texto: str | None = None,
           db: Session = Depends(get_db), u: UsuarioSesion = Depends(usuario_sesion)):
    validar(u, VENTANA[tipo], "CONSULTAR")
    E = m.COMMastEntrada
    q = select(E).where(E.intCOMTipoCompraLink == _tipo_id(db, tipo)).order_by(E.intCOMMastEntradaKey.desc())
    if desde:
        q = q.where(E.dteFecha >= desde)
    if hasta:
        q = q.where(E.dteFecha <= hasta)
    if texto:
        q = q.where(E.vchFolio.contains(texto) | E.vchFactura.contains(texto))
    ocs = {o.intCOMMastOrdenCompraKey: o for o in db.scalars(select(m.COMMastOrdenCompra))}
    provs = nombres(db, m.COMMastProveedor, lambda o: o.vchRazonSocial)
    alms = nombres(db, m.INVAlmacen)
    mon = nombres(db, m.GENMoneda, lambda o: o.vchClave)
    est = estatus_mapa(db, "ENT")
    salida = []
    for e in db.scalars(q.limit(1000)):
        oc = ocs.get(e.intCOMMastOrdenCompraLink)
        salida.append({**e.to_dict(), "ordenCompra": oc.vchFolio, "proveedor": provs.get(oc.intCOMMastProveedorLink),
                       "moneda": mon.get(oc.intGENMonedaLink), "almacen": alms.get(e.intINVAlmacenLink),
                       "estatus": est.get(e.intGENEstatusLink)})
    return salida


@router.get("/ordenes-pendientes")
def ordenes_pendientes(tipo: str = "MAT", db: Session = Depends(get_db), u: UsuarioSesion = Depends(usuario_sesion)):
    """OC autorizadas o parciales con cantidades por recibir."""
    validar(u, VENTANA[tipo], "ALTA")
    O = m.COMMastOrdenCompra
    est = [estatus_id(db, "OC", c) for c in ("AUTORIZADA", "PARCIAL")]
    provs = nombres(db, m.COMMastProveedor, lambda o: o.vchRazonSocial)
    mon = nombres(db, m.GENMoneda, lambda o: o.vchClave)
    est_map = estatus_mapa(db, "OC")
    return [{"intCOMMastOrdenCompraKey": o.intCOMMastOrdenCompraKey, "vchFolio": o.vchFolio, "dteFecha": o.dteFecha,
             "proveedor": provs.get(o.intCOMMastProveedorLink), "moneda": mon.get(o.intGENMonedaLink), "decTotal": o.decTotal,
             "estatus": est_map.get(o.intGENEstatusLink), "intGENUbicacionLink": o.intGENUbicacionLink}
            for o in db.scalars(select(O).where(O.intGENEstatusLink.in_(est), O.intCOMTipoCompraLink == _tipo_id(db, tipo))
                                .order_by(O.intCOMMastOrdenCompraKey))]


@router.get("/{id}")
def obtener(id: int, db: Session = Depends(get_db), u: UsuarioSesion = Depends(usuario_sesion)):
    e = db.get(m.COMMastEntrada, id)
    if e is None:
        raise no_encontrado("Entrada")
    tipo = svc.tipo_compra_clave(db, e.intCOMTipoCompraLink)
    validar(u, VENTANA[tipo], "CONSULTAR")
    oc = db.get(m.COMMastOrdenCompra, e.intCOMMastOrdenCompraLink)
    d = e.to_dict()
    d.update({
        "tipoClave": tipo, "ordenCompra": oc.vchFolio, "moneda": nombres(db, m.GENMoneda, lambda o: o.vchClave).get(oc.intGENMonedaLink),
        "proveedor": nombres(db, m.COMMastProveedor, lambda o: o.vchRazonSocial).get(oc.intCOMMastProveedorLink),
        "almacen": nombres(db, m.INVAlmacen).get(e.intINVAlmacenLink), "estatus": estatus_mapa(db, "ENT").get(e.intGENEstatusLink),
    })
    um = nombres(db, m.GENUnidadMedida, lambda o: o.vchClave)
    dets_oc = {x.intCOMDetOrdenCompraKey: x for x in db.scalars(select(m.COMDetOrdenCompra).where(
        m.COMDetOrdenCompra.intCOMMastOrdenCompraLink == oc.intCOMMastOrdenCompraKey))}
    d["partidas"] = []
    for p in db.scalars(select(m.COMDetEntrada).where(m.COMDetEntrada.intCOMMastEntradaLink == id)):
        od = dets_oc[p.intCOMDetOrdenCompraLink]
        d["partidas"].append({**p.to_dict(), "intPartida": od.intPartida, "vchDescripcion": od.vchDescripcion,
                              "unidad": um.get(od.intGENUnidadMedidaLink), "decCantidadOC": od.decCantidad})
    d["historial"] = historial(db, "ENT", id)
    d["acciones"] = ["CANCELAR"] if (estatus_clave(db, e.intGENEstatusLink) == "REGISTRADA" and u.puede(VENTANA[tipo], "CANCELAR")) else []
    return d


@router.post("")
def crear(datos: EntradaIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(usuario_sesion)):
    oc = db.scalars(select(m.COMMastOrdenCompra).where(
        m.COMMastOrdenCompra.intCOMMastOrdenCompraKey == datos.intCOMMastOrdenCompraLink).with_for_update()).one_or_none()
    if oc is None:
        raise no_encontrado("Orden de compra")
    tipo = svc.tipo_compra_clave(db, oc.intCOMTipoCompraLink)
    validar(u, VENTANA[tipo], "ALTA")
    if estatus_clave(db, oc.intGENEstatusLink) not in ("AUTORIZADA", "PARCIAL"):
        raise ErrorNegocio("Solo se pueden registrar entradas de órdenes Autorizadas o Parciales")
    if tipo == "MAT":
        alm = db.get(m.INVAlmacen, datos.intINVAlmacenLink or 0)
        if alm is None or not alm.bitActivo:
            raise ErrorNegocio("Seleccione el almacén de entrada")
    if not datos.partidas:
        raise ErrorNegocio("Indique al menos una partida a recibir")
    fecha = datos.dteFecha or date.today()
    tc = tipo_cambio(db, oc.intGENMonedaLink, fecha)
    e = m.COMMastEntrada(
        vchFolio=siguiente_folio(db, FOLIO[tipo]), dteFecha=fecha, intCOMTipoCompraLink=oc.intCOMTipoCompraLink,
        intCOMMastOrdenCompraLink=oc.intCOMMastOrdenCompraKey, intINVAlmacenLink=datos.intINVAlmacenLink if tipo == "MAT" else None,
        vchFactura=datos.vchFactura, vchRemision=datos.vchRemision, vchObservaciones=datos.vchObservaciones,
        decTipoCambio=tc, intGENEstatusLink=estatus_id(db, "ENT", "REGISTRADA"),
    )
    db.add(e)
    db.flush()
    subtotal = Decimal(0)
    vistos = set()
    for i, p in enumerate(datos.partidas, start=1):
        od = db.get(m.COMDetOrdenCompra, p.intCOMDetOrdenCompraLink)
        if od is None or od.intCOMMastOrdenCompraLink != oc.intCOMMastOrdenCompraKey or od.intCOMDetOrdenCompraKey in vistos:
            raise ErrorNegocio(f"Partida {i}: no pertenece a la orden de compra o está repetida")
        vistos.add(od.intCOMDetOrdenCompraKey)
        pendiente = Decimal(od.decCantidad) - Decimal(od.decCantidadRecibida)
        if tipo == "SER":
            pct = p.decPorcentajeAvance or Decimal(0)
            recibido_pct = Decimal(od.decCantidadRecibida) / Decimal(od.decCantidad) * 100
            if pct <= 0 or pct + recibido_pct > Decimal("100.0001"):
                raise ErrorNegocio(f"Partida {od.intPartida}: el avance debe ser mayor a 0 y el acumulado no puede exceder 100% "
                                   f"(acumulado actual {recibido_pct:.2f}%)")
            cantidad = min(redondear(Decimal(od.decCantidad) * pct / 100, "0.0001"), pendiente)
        else:
            cantidad = p.decCantidad or Decimal(0)
            pct = redondear(cantidad / Decimal(od.decCantidad) * 100, "0.0001")
            if cantidad <= 0 or cantidad > pendiente:
                raise ErrorNegocio(f"Partida {od.intPartida}: la cantidad debe ser mayor a 0 y no exceder lo pendiente ({pendiente:g})")
        importe = redondear(cantidad * Decimal(od.decPrecioUnitario))
        costo_mb = redondear(Decimal(od.decPrecioUnitario) * tc, "0.000001")
        det = m.COMDetEntrada(intCOMMastEntradaLink=e.intCOMMastEntradaKey, intCOMDetOrdenCompraLink=od.intCOMDetOrdenCompraKey,
                              decCantidad=cantidad, decPorcentajeAvance=pct, decPrecioUnitario=od.decPrecioUnitario,
                              decSubtotal=importe, decCostoUnitarioMonedaBase=costo_mb)
        db.add(det)
        db.flush()
        od.decCantidadRecibida = Decimal(od.decCantidadRecibida) + cantidad
        subtotal += importe
        if tipo == "MAT" and od.intINVMaterialLink:
            mat = db.get(m.INVMaterial, od.intINVMaterialLink)
            if mat.bitInventariable:
                inventario.registrar_entrada(
                    db, almacen_id=e.intINVAlmacenLink, material_id=mat.intINVMaterialKey, cantidad=cantidad,
                    costo_unitario=costo_mb, det_entrada_id=det.intCOMDetEntradaKey, documento="ENT",
                    documento_id=e.intCOMMastEntradaKey, folio=e.vchFolio)
    e.decSubtotal = subtotal
    e.decSubtotalMonedaBase = redondear(subtotal * tc)
    bitacora(db, "ENT", e.intCOMMastEntradaKey, "ALTA", None, "REGISTRADA")
    bitacora(db, "OC", oc.intCOMMastOrdenCompraKey, "ENTRADA", comentario=f"Entrada {e.vchFolio}")
    db.flush()
    svc.recalcular_oc_recepcion(db, oc)
    db.commit()
    return {"id": e.intCOMMastEntradaKey, "folio": e.vchFolio, "estatusOC": estatus_clave(db, oc.intGENEstatusLink)}


@router.post("/{id}/cancelar")
def cancelar(id: int, datos: MotivoIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(usuario_sesion)):
    e = db.get(m.COMMastEntrada, id)
    if e is None:
        raise no_encontrado("Entrada")
    tipo = svc.tipo_compra_clave(db, e.intCOMTipoCompraLink)
    validar(u, VENTANA[tipo], "CANCELAR")
    if estatus_clave(db, e.intGENEstatusLink) != "REGISTRADA":
        raise ErrorNegocio("La entrada ya está cancelada")
    if not (datos.motivo or "").strip():
        raise ErrorNegocio("Indique el motivo de la cancelación")
    oc = db.get(m.COMMastOrdenCompra, e.intCOMMastOrdenCompraLink)
    for det in db.scalars(select(m.COMDetEntrada).where(m.COMDetEntrada.intCOMMastEntradaLink == id)):
        inventario.cancelar_capa(db, det.intCOMDetEntradaKey, "ENT", id, e.vchFolio)
        od = db.get(m.COMDetOrdenCompra, det.intCOMDetOrdenCompraLink)
        od.decCantidadRecibida = Decimal(od.decCantidadRecibida) - Decimal(det.decCantidad)
    e.vchMotivoCancelacion = datos.motivo
    svc.cambiar_estatus(db, e, "ENT", "CANCELADA", "CANCELA", datos.motivo)
    bitacora(db, "OC", oc.intCOMMastOrdenCompraKey, "CANCELA_ENTRADA", comentario=f"Entrada {e.vchFolio} cancelada")
    db.flush()
    svc.recalcular_oc_recepcion(db, oc)
    db.commit()
    return {"ok": True}
