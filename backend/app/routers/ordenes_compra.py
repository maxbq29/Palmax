from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models as m
from ..database import get_db
from ..deps import UsuarioSesion, requiere
from ..errors import ErrorNegocio, no_encontrado
from ..services import compras as svc
from ..services import presupuesto
from ..services.comun import bitacora, estatus_clave, estatus_id, estatus_mapa, historial, nombres, parametro, redondear, siguiente_folio, tipo_cambio

router = APIRouter(prefix="/api/ordenes-compra", tags=["Órdenes de compra"])
V = "COM_ORDEN_COMPRA"


class PartidaOCIn(BaseModel):
    intCOMDetRequisicionLink: int
    decCantidad: Decimal
    decPrecioUnitario: Decimal
    decTasaIVA: Decimal = Decimal(16)
    decTasaRetencionIVA: Decimal = Decimal(0)
    decTasaRetencionISR: Decimal = Decimal(0)


class OrdenCompraIn(BaseModel):
    dteFecha: date | None = None
    dteFechaEntrega: date | None = None
    intCOMMastProveedorLink: int
    intGENMonedaLink: int
    intGENCondicionPagoLink: int
    intGENFormaPagoLink: int | None = None
    intGENUbicacionLink: int
    intCOMDetRequisicionCotizacionLink: int
    vchObservaciones: str | None = None
    partidas: list[PartidaOCIn]


class MotivoIn(BaseModel):
    motivo: str | None = None


def _etiquetas(db: Session) -> dict:
    return {
        "prov": nombres(db, m.COMMastProveedor, lambda o: o.vchRazonSocial),
        "usr": nombres(db, m.SEGUsuario),
        "tipo": nombres(db, m.COMTipoCompra),
        "mon": nombres(db, m.GENMoneda, lambda o: o.vchClave),
        "ubi": nombres(db, m.GENUbicacion),
        "cond": nombres(db, m.GENCondicionPago),
        "fp": nombres(db, m.GENFormaPago),
        "est": estatus_mapa(db, "OC"),
    }


def _encabezado(o: m.COMMastOrdenCompra, e: dict) -> dict:
    d = o.to_dict()
    d.update({
        "proveedor": e["prov"].get(o.intCOMMastProveedorLink), "comprador": e["usr"].get(o.intSEGUsuarioCompradorLink),
        "tipo": e["tipo"].get(o.intCOMTipoCompraLink), "moneda": e["mon"].get(o.intGENMonedaLink),
        "ubicacion": e["ubi"].get(o.intGENUbicacionLink), "condicionPago": e["cond"].get(o.intGENCondicionPagoLink),
        "formaPago": e["fp"].get(o.intGENFormaPagoLink), "estatus": e["est"].get(o.intGENEstatusLink),
    })
    return d


@router.get("")
def listar(estatus: str | None = None, tipo: int | None = None, proveedor: int | None = None, desde: date | None = None,
           hasta: date | None = None, texto: str | None = None, db: Session = Depends(get_db), _u=Depends(requiere(V))):
    O = m.COMMastOrdenCompra
    q = select(O).where(O.bitActivo == True).order_by(O.intCOMMastOrdenCompraKey.desc())  # noqa: E712
    if estatus:
        q = q.where(O.intGENEstatusLink.in_([estatus_id(db, "OC", e) for e in estatus.split(",")]))
    if tipo:
        q = q.where(O.intCOMTipoCompraLink == tipo)
    if proveedor:
        q = q.where(O.intCOMMastProveedorLink == proveedor)
    if desde:
        q = q.where(O.dteFecha >= desde)
    if hasta:
        q = q.where(O.dteFecha <= hasta)
    if texto:
        q = q.where(O.vchFolio.contains(texto) | O.vchObservaciones.contains(texto))
    e = _etiquetas(db)
    return [_encabezado(o, e) for o in db.scalars(q.limit(1000))]


@router.get("/cotizaciones")
def cotizaciones(requisiciones: str, db: Session = Depends(get_db), _u=Depends(requiere(V))):
    """Cotizaciones de las requisiciones indicadas (ids separados por coma) para seleccionar en la OC."""
    ids = [int(x) for x in requisiciones.split(",") if x.strip().isdigit()]
    provs = nombres(db, m.COMMastProveedor, lambda o: o.vchRazonSocial)
    mon = nombres(db, m.GENMoneda, lambda o: o.vchClave)
    folios = nombres(db, m.COMMastRequisicion, lambda o: o.vchFolio)
    C = m.COMDetRequisicionCotizacion
    return [{**c.to_dict(), "proveedor": provs.get(c.intCOMMastProveedorLink), "moneda": mon.get(c.intGENMonedaLink),
             "requisicion": folios.get(c.intCOMMastRequisicionLink), "tieneArchivo": bool(c.vchArchivoNombre)}
            for c in db.scalars(select(C).where(C.intCOMMastRequisicionLink.in_(ids or [0]), C.bitActivo == True))]  # noqa: E712


def acciones(db: Session, o: m.COMMastOrdenCompra, u: UsuarioSesion) -> list[str]:
    est = estatus_clave(db, o.intGENEstatusLink)
    salida = []
    if est == "PENDIENTE":
        A = m.COMDetOrdenCompraAutorizacion
        alguna = db.scalars(select(A).where(A.intCOMMastOrdenCompraLink == o.intCOMMastOrdenCompraKey,
                                            A.intGENEstatusLink == estatus_id(db, "AUT", "AUTORIZADA"))).first()
        if alguna is None and u.puede(V, "MODIFICAR"):
            salida.append("MODIFICAR")
        if svc.pasos_del_usuario(db, o.intCOMMastOrdenCompraKey, u.id):
            if u.puede(V, "AUTORIZAR"):
                salida.append("AUTORIZAR")
            if u.puede(V, "RECHAZAR"):
                salida.append("RECHAZAR")
    if est in ("PENDIENTE", "AUTORIZADA") and u.puede(V, "CANCELAR"):
        salida.append("CANCELAR")
    if est in ("AUTORIZADA", "PARCIAL"):
        clave = svc.tipo_compra_clave(db, o.intCOMTipoCompraLink)
        ventana = "COM_ENTRADA_ALMACEN" if clave == "MAT" else "COM_ENTRADA_SERVICIO"
        if u.puede(ventana, "ALTA"):
            salida.append("ENTRADA")
    return salida


@router.get("/{id}")
def obtener(id: int, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V))):
    o = db.get(m.COMMastOrdenCompra, id)
    if o is None:
        raise no_encontrado("Orden de compra")
    d = _encabezado(o, _etiquetas(db))
    um = nombres(db, m.GENUnidadMedida, lambda x: x.vchClave)
    ctas = nombres(db, m.PTOCuentaContable, lambda x: f"{x.vchCuenta} - {x.vchNombre}")
    ccs = nombres(db, m.PTOCentroCosto, lambda x: f"{x.vchClave} - {x.vchNombre}")
    mats = nombres(db, m.INVMaterial, lambda x: x.vchClave)
    servs = nombres(db, m.COMServicio, lambda x: x.vchClave)
    reqdet = {x.intCOMDetRequisicionKey: x for x in db.scalars(select(m.COMDetRequisicion).join(
        m.COMDetOrdenCompra, m.COMDetOrdenCompra.intCOMDetRequisicionLink == m.COMDetRequisicion.intCOMDetRequisicionKey).where(
        m.COMDetOrdenCompra.intCOMMastOrdenCompraLink == id))}
    folios_req = nombres(db, m.COMMastRequisicion, lambda x: x.vchFolio)
    d["partidas"] = []
    for p in db.scalars(select(m.COMDetOrdenCompra).where(m.COMDetOrdenCompra.intCOMMastOrdenCompraLink == id,
                                                          m.COMDetOrdenCompra.bitActivo == True).order_by(m.COMDetOrdenCompra.intPartida)):  # noqa: E712
        rd = reqdet.get(p.intCOMDetRequisicionLink)
        d["partidas"].append({
            **p.to_dict(), "unidad": um.get(p.intGENUnidadMedidaLink), "cuenta": ctas.get(p.intPTOCuentaContableLink),
            "centro": ccs.get(p.intPTOCentroCostoLink), "codigo": mats.get(p.intINVMaterialLink) or servs.get(p.intCOMServicioLink),
            "requisicion": folios_req.get(rd.intCOMMastRequisicionLink) if rd else None,
            "intCOMMastRequisicionKey": rd.intCOMMastRequisicionLink if rd else None,
            "decCantidadPendiente": Decimal(p.decCantidad) - Decimal(p.decCantidadRecibida),
            "decPorcentajeRecibido": redondear(Decimal(p.decCantidadRecibida) / Decimal(p.decCantidad) * 100) if p.decCantidad else 0,
        })
    niveles = nombres(db, m.COMNivelAutorizacion)
    est_aut = estatus_mapa(db, "AUT")
    usuarios = nombres(db, m.SEGUsuario)
    actuales = {p.intCOMDetOrdenCompraAutorizacionKey for p in svc.pasos_actuales(db, id)}
    responsables = {c.intPTOCentroCostoKey: usuarios.get(c.intSEGUsuarioResponsableLink) for c in db.scalars(select(m.PTOCentroCosto))}
    autorizadores: dict[int, list[str]] = {}
    for au in db.scalars(select(m.COMNivelAutorizacionUsuario).where(m.COMNivelAutorizacionUsuario.bitActivo == True)):  # noqa: E712
        autorizadores.setdefault(au.intCOMNivelAutorizacionLink, []).append(usuarios.get(au.intSEGUsuarioLink))
    d["autorizaciones"] = [{
        **a.to_dict(), "nivel": niveles.get(a.intCOMNivelAutorizacionLink), "centro": ccs.get(a.intPTOCentroCostoLink),
        "estatus": est_aut.get(a.intGENEstatusLink), "autorizo": usuarios.get(a.intSEGUsuarioAutorizaLink),
        "esActual": a.intCOMDetOrdenCompraAutorizacionKey in actuales,
        "posibles": [responsables.get(a.intPTOCentroCostoLink)] if a.intPTOCentroCostoLink else autorizadores.get(a.intCOMNivelAutorizacionLink, []),
    } for a in db.scalars(select(m.COMDetOrdenCompraAutorizacion).where(
        m.COMDetOrdenCompraAutorizacion.intCOMMastOrdenCompraLink == id).order_by(
        m.COMDetOrdenCompraAutorizacion.intOrden, m.COMDetOrdenCompraAutorizacion.intCOMDetOrdenCompraAutorizacionKey))]
    cot = db.get(m.COMDetRequisicionCotizacion, o.intCOMDetRequisicionCotizacionLink) if o.intCOMDetRequisicionCotizacionLink else None
    d["cotizacion"] = None if cot is None else {
        **cot.to_dict(), "proveedor": nombres(db, m.COMMastProveedor, lambda x: x.vchRazonSocial).get(cot.intCOMMastProveedorLink),
        "requisicion": folios_req.get(cot.intCOMMastRequisicionLink), "tieneArchivo": bool(cot.vchArchivoNombre)}
    prov = db.get(m.COMMastProveedor, o.intCOMMastProveedorLink)
    d["proveedorDatos"] = {k: getattr(prov, k) for k in ("vchClave", "vchRazonSocial", "vchRFC", "vchDireccion", "vchCiudad",
                                                          "vchCodigoPostal", "vchTelefono", "vchCorreo")}
    d["entradas"] = [{"intCOMMastEntradaKey": e.intCOMMastEntradaKey, "vchFolio": e.vchFolio, "dteFecha": e.dteFecha,
                      "decSubtotal": e.decSubtotal, "estatus": estatus_mapa(db, "ENT").get(e.intGENEstatusLink)}
                     for e in db.scalars(select(m.COMMastEntrada).where(m.COMMastEntrada.intCOMMastOrdenCompraLink == id))]
    d["empresa"] = {k: parametro(db, f"EMPRESA_{k.upper()}") for k in ("nombre", "rfc", "direccion")}
    d["historial"] = historial(db, "OC", id)
    d["acciones"] = acciones(db, o, u)
    return d


def _armar(db: Session, datos: OrdenCompraIn, oc_id: int | None):
    if not datos.partidas:
        raise ErrorNegocio("La orden de compra debe tener al menos una partida")
    prov = db.get(m.COMMastProveedor, datos.intCOMMastProveedorLink)
    if prov is None or not prov.bitActivo:
        raise ErrorNegocio("Proveedor no válido")
    req_validos = [estatus_id(db, "REQ", c) for c in ("AUTORIZADA", "PARCIAL", "COMPLETA" if oc_id else "AUTORIZADA")]
    vigentes = [estatus_id(db, "OC", c) for c in svc.VIGENTES_OC]
    tipos, reqs, partidas, dets_req = set(), set(), [], []
    vistos = set()
    for i, p in enumerate(datos.partidas, start=1):
        if p.intCOMDetRequisicionLink in vistos:
            raise ErrorNegocio(f"Partida {i}: la partida de requisición está repetida")
        vistos.add(p.intCOMDetRequisicionLink)
        rd = db.get(m.COMDetRequisicion, p.intCOMDetRequisicionLink)
        if rd is None or not rd.bitActivo:
            raise ErrorNegocio(f"Partida {i}: partida de requisición no válida")
        req = db.get(m.COMMastRequisicion, rd.intCOMMastRequisicionLink)
        if req.intGENEstatusLink not in req_validos:
            raise ErrorNegocio(f"Partida {i}: la requisición {req.vchFolio} no está autorizada")
        # cantidad ya ordenada en otras OC vigentes
        otras = sum((Decimal(x.decCantidad) for x, o in db.execute(
            select(m.COMDetOrdenCompra, m.COMMastOrdenCompra).join(
                m.COMMastOrdenCompra, m.COMMastOrdenCompra.intCOMMastOrdenCompraKey == m.COMDetOrdenCompra.intCOMMastOrdenCompraLink)
            .where(m.COMDetOrdenCompra.intCOMDetRequisicionLink == rd.intCOMDetRequisicionKey,
                   m.COMMastOrdenCompra.intGENEstatusLink.in_(vigentes),
                   m.COMMastOrdenCompra.intCOMMastOrdenCompraKey != (oc_id or 0))).all()), Decimal(0))
        pendiente = Decimal(rd.decCantidad) - otras
        if p.decCantidad <= 0 or p.decCantidad > pendiente:
            raise ErrorNegocio(f"Partida {i}: la cantidad debe ser mayor a cero y no exceder lo pendiente ({pendiente:g})")
        if p.decPrecioUnitario <= 0:
            raise ErrorNegocio(f"Partida {i}: el precio unitario debe ser mayor a cero")
        for tasa in (p.decTasaIVA, p.decTasaRetencionIVA, p.decTasaRetencionISR):
            if tasa < 0 or tasa > 100:
                raise ErrorNegocio(f"Partida {i}: las tasas de impuestos deben estar entre 0 y 100")
        tipos.add(req.intCOMTipoCompraLink)
        reqs.add(req.intCOMMastRequisicionKey)
        det = m.COMDetOrdenCompra(
            intPartida=i, intCOMDetRequisicionLink=rd.intCOMDetRequisicionKey, intINVMaterialLink=rd.intINVMaterialLink,
            intCOMServicioLink=rd.intCOMServicioLink, vchDescripcion=rd.vchDescripcion, intGENUnidadMedidaLink=rd.intGENUnidadMedidaLink,
            intPTOCentroCostoLink=req.intPTOCentroCostoLink, intPTOCuentaContableLink=rd.intPTOCuentaContableLink,
            decCantidad=p.decCantidad, decPrecioUnitario=p.decPrecioUnitario, decTasaIVA=p.decTasaIVA,
            decTasaRetencionIVA=p.decTasaRetencionIVA, decTasaRetencionISR=p.decTasaRetencionISR, decCantidadRecibida=0,
        )
        svc.calcular_partida(det)
        partidas.append(det)
        dets_req.append((rd, req, p.decCantidad))
    if len(tipos) > 1:
        raise ErrorNegocio("No se pueden mezclar partidas de materiales y servicios en la misma orden de compra")
    cot = db.get(m.COMDetRequisicionCotizacion, datos.intCOMDetRequisicionCotizacionLink)
    if cot is None or not cot.bitActivo or cot.intCOMMastRequisicionLink not in reqs:
        raise ErrorNegocio("Seleccione una cotización válida de las requisiciones incluidas en la orden de compra")
    return partidas, dets_req, tipos.pop(), reqs


def _validar_presupuesto(db: Session, fecha: date, tc: Decimal, partidas, dets_req, oc_id: int | None):
    """La OC libera lo requisitado de las partidas y compromete su propio subtotal."""
    items = []
    for det, (rd, req, cantidad) in zip(partidas, dets_req):
        liberado = cantidad * Decimal(rd.decPrecioEstimado) * Decimal(req.decTipoCambio)
        items.append((det.intPTOCentroCostoLink, det.intPTOCuentaContableLink, det.decSubtotal * tc - liberado))
    necesidades = svc.necesidades_por_centro(items)
    if oc_id:  # al editar, el comprometido actual de esta OC ya está considerado
        o = db.get(m.COMMastOrdenCompra, oc_id)
        for x in db.scalars(select(m.COMDetOrdenCompra).where(m.COMDetOrdenCompra.intCOMMastOrdenCompraLink == oc_id)):
            rd = db.get(m.COMDetRequisicion, x.intCOMDetRequisicionLink)
            req = db.get(m.COMMastRequisicion, rd.intCOMMastRequisicionLink)
            necesidades[(x.intPTOCentroCostoLink, x.intPTOCuentaContableLink)] -= (
                Decimal(x.decSubtotal) * Decimal(o.decTipoCambio) - Decimal(x.decCantidad) * Decimal(rd.decPrecioEstimado) * Decimal(req.decTipoCambio))
    return presupuesto.validar(db, fecha, necesidades)


def _guardar(db: Session, o: m.COMMastOrdenCompra, datos: OrdenCompraIn, u: UsuarioSesion, nuevo: bool):
    partidas, dets_req, tipo, reqs = _armar(db, datos, None if nuevo else o.intCOMMastOrdenCompraKey)
    fecha = o.dteFecha if not nuevo else (datos.dteFecha or date.today())
    tc = tipo_cambio(db, datos.intGENMonedaLink, fecha)
    advertencias = _validar_presupuesto(db, fecha, tc, partidas, dets_req, None if nuevo else o.intCOMMastOrdenCompraKey)
    reqs_previas = set() if nuevo else svc.requisiciones_de_oc(db, o.intCOMMastOrdenCompraKey)
    o.dteFecha, o.dteFechaEntrega, o.intCOMTipoCompraLink = fecha, datos.dteFechaEntrega, tipo
    o.intCOMMastProveedorLink, o.intGENMonedaLink, o.decTipoCambio = datos.intCOMMastProveedorLink, datos.intGENMonedaLink, tc
    o.intGENCondicionPagoLink, o.intGENFormaPagoLink = datos.intGENCondicionPagoLink, datos.intGENFormaPagoLink
    o.intGENUbicacionLink, o.intCOMDetRequisicionCotizacionLink = datos.intGENUbicacionLink, datos.intCOMDetRequisicionCotizacionLink
    o.vchObservaciones = datos.vchObservaciones
    svc.totalizar_oc(o, partidas)
    if nuevo:
        o.vchFolio = siguiente_folio(db, "OC")
        o.intSEGUsuarioCompradorLink = u.id
        o.intGENEstatusLink = estatus_id(db, "OC", "PENDIENTE")
        db.add(o)
        db.flush()
        bitacora(db, "OC", o.intCOMMastOrdenCompraKey, "ALTA", None, "PENDIENTE")
    else:
        for viejo in db.scalars(select(m.COMDetOrdenCompra).where(m.COMDetOrdenCompra.intCOMMastOrdenCompraLink == o.intCOMMastOrdenCompraKey)):
            db.delete(viejo)
        db.flush()
        bitacora(db, "OC", o.intCOMMastOrdenCompraKey, "MODIFICA")
    for det in partidas:
        det.intCOMMastOrdenCompraLink = o.intCOMMastOrdenCompraKey
        db.add(det)
    db.flush()
    # marca la cotización como seleccionada en su requisición
    cot = db.get(m.COMDetRequisicionCotizacion, datos.intCOMDetRequisicionCotizacionLink)
    for otra in db.scalars(select(m.COMDetRequisicionCotizacion).where(
            m.COMDetRequisicionCotizacion.intCOMMastRequisicionLink == cot.intCOMMastRequisicionLink)):
        otra.bitSeleccionada = otra.intCOMDetRequisicionCotizacionKey == cot.intCOMDetRequisicionCotizacionKey
    pasos = svc.generar_autorizaciones(db, o, [p.intPTOCentroCostoLink for p in partidas])
    if pasos == 0:
        svc.cambiar_estatus(db, o, "OC", "AUTORIZADA", "AUTORIZA", "No requiere autorización por monto")
    db.flush()
    for req_id in reqs | reqs_previas:
        svc.recalcular_requisicion(db, req_id)
    db.commit()
    return {"id": o.intCOMMastOrdenCompraKey, "folio": o.vchFolio, "advertencias": advertencias}


@router.post("")
def crear(datos: OrdenCompraIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "ALTA"))):
    return _guardar(db, m.COMMastOrdenCompra(), datos, u, True)


@router.put("/{id}")
def modificar(id: int, datos: OrdenCompraIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "MODIFICAR"))):
    o = db.get(m.COMMastOrdenCompra, id)
    if o is None:
        raise no_encontrado("Orden de compra")
    if "MODIFICAR" not in acciones(db, o, u):
        raise ErrorNegocio("Solo se pueden modificar órdenes Pendientes que aún no tengan ninguna autorización")
    return _guardar(db, o, datos, u, False)


@router.post("/{id}/autorizar")
def autorizar(id: int, datos: MotivoIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "AUTORIZAR"))):
    o = db.get(m.COMMastOrdenCompra, id)
    if o is None:
        raise no_encontrado("Orden de compra")
    svc.autorizar_oc(db, o, u.id, datos.motivo)
    db.commit()
    return {"ok": True, "estatus": estatus_clave(db, o.intGENEstatusLink)}


@router.post("/{id}/rechazar")
def rechazar(id: int, datos: MotivoIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "RECHAZAR"))):
    o = db.get(m.COMMastOrdenCompra, id)
    if o is None:
        raise no_encontrado("Orden de compra")
    svc.rechazar_oc(db, o, u.id, (datos.motivo or "").strip())
    db.commit()
    return {"ok": True}


@router.post("/{id}/cancelar")
def cancelar(id: int, datos: MotivoIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "CANCELAR"))):
    o = db.get(m.COMMastOrdenCompra, id)
    if o is None:
        raise no_encontrado("Orden de compra")
    if estatus_clave(db, o.intGENEstatusLink) not in ("PENDIENTE", "AUTORIZADA"):
        raise ErrorNegocio("Solo se pueden cancelar órdenes Pendientes o Autorizadas sin entradas")
    if not (datos.motivo or "").strip():
        raise ErrorNegocio("Indique el motivo de la cancelación")
    o.vchMotivoCancelacion = datos.motivo
    svc.cambiar_estatus(db, o, "OC", "CANCELADA", "CANCELA", datos.motivo)
    db.flush()
    for req_id in svc.requisiciones_de_oc(db, id):
        svc.recalcular_requisicion(db, req_id)
    db.commit()
    return {"ok": True}
