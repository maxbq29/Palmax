from datetime import date, datetime
from decimal import Decimal
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models as m
from ..config import settings
from ..database import get_db
from ..deps import UsuarioSesion, requiere, usuario_sesion, validar
from ..errors import ErrorNegocio, no_encontrado
from ..services import presupuesto
from ..services.comun import bitacora, estatus_clave, estatus_id, estatus_mapa, historial, nombres, parametro, redondear, siguiente_folio, tipo_cambio
from ..services.compras import cambiar_estatus, necesidades_por_centro, tipo_compra_clave

router = APIRouter(prefix="/api/requisiciones", tags=["Requisiciones"])
V = "COM_REQUISICION"


class PartidaIn(BaseModel):
    intINVMaterialLink: int | None = None
    intCOMServicioLink: int | None = None
    vchDescripcion: str | None = None
    intGENUnidadMedidaLink: int | None = None
    intPTOCuentaContableLink: int
    decCantidad: Decimal
    decPrecioEstimado: Decimal = Decimal(0)


class RequisicionIn(BaseModel):
    dteFecha: date | None = None
    dteFechaRequerida: date | None = None
    intCOMTipoCompraLink: int
    intCOMPrioridadLink: int
    intPTOCentroCostoLink: int
    intGENUbicacionLink: int
    intGENMonedaLink: int
    vchJustificacion: str | None = None
    partidas: list[PartidaIn]


class MotivoIn(BaseModel):
    motivo: str | None = None


# ---------------------------------------------------------------- consultas
def _etiquetas(db: Session) -> dict:
    return {
        "cc": nombres(db, m.PTOCentroCosto, lambda o: f"{o.vchClave} - {o.vchNombre}"),
        "usr": nombres(db, m.SEGUsuario),
        "tipo": nombres(db, m.COMTipoCompra),
        "prio": nombres(db, m.COMPrioridad),
        "mon": nombres(db, m.GENMoneda, lambda o: o.vchClave),
        "ubi": nombres(db, m.GENUbicacion),
        "est": estatus_mapa(db, "REQ"),
    }


def _encabezado(r: m.COMMastRequisicion, e: dict) -> dict:
    d = r.to_dict()
    d.update({
        "centro": e["cc"].get(r.intPTOCentroCostoLink), "solicitante": e["usr"].get(r.intSEGUsuarioSolicitanteLink),
        "tipo": e["tipo"].get(r.intCOMTipoCompraLink), "prioridad": e["prio"].get(r.intCOMPrioridadLink),
        "moneda": e["mon"].get(r.intGENMonedaLink), "ubicacion": e["ubi"].get(r.intGENUbicacionLink),
        "estatus": e["est"].get(r.intGENEstatusLink), "autoriza": e["usr"].get(r.intSEGUsuarioAutorizaLink),
    })
    return d


@router.get("")
def listar(estatus: str | None = None, desde: date | None = None, hasta: date | None = None, texto: str | None = None,
           db: Session = Depends(get_db), _u=Depends(requiere(V))):
    R = m.COMMastRequisicion
    q = select(R).where(R.bitActivo == True).order_by(R.intCOMMastRequisicionKey.desc())  # noqa: E712
    if estatus:
        q = q.where(R.intGENEstatusLink == estatus_id(db, "REQ", estatus))
    if desde:
        q = q.where(R.dteFecha >= desde)
    if hasta:
        q = q.where(R.dteFecha <= hasta)
    if texto:
        q = q.where((R.vchFolio.contains(texto)) | (R.vchJustificacion.contains(texto)))
    e = _etiquetas(db)
    return [_encabezado(r, e) for r in db.scalars(q.limit(1000))]


@router.get("/asignaciones")
def asignaciones(db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V))):
    """Centros de costos, cuentas, materiales y servicios que el usuario puede usar en sus requisiciones."""
    cc_q = select(m.PTOCentroCosto).where(m.PTOCentroCosto.bitActivo == True).order_by(m.PTOCentroCosto.vchClave)  # noqa: E712
    cta_q = select(m.PTOCuentaContable).where(m.PTOCuentaContable.bitActivo == True, m.PTOCuentaContable.bitAfectable == True)  # noqa: E712
    if not u.es_admin:
        cc_q = cc_q.where(m.PTOCentroCosto.intPTOCentroCostoKey.in_(select(m.PTOUsuarioCentroCosto.intPTOCentroCostoLink).where(
            m.PTOUsuarioCentroCosto.intSEGUsuarioLink == u.id, m.PTOUsuarioCentroCosto.bitActivo == True)))  # noqa: E712
        cta_q = cta_q.where(m.PTOCuentaContable.intPTOCuentaContableKey.in_(select(m.PTOUsuarioCuentaContable.intPTOCuentaContableLink).where(
            m.PTOUsuarioCuentaContable.intSEGUsuarioLink == u.id, m.PTOUsuarioCuentaContable.bitActivo == True)))  # noqa: E712
    um = nombres(db, m.GENUnidadMedida, lambda o: o.vchClave)
    return {
        "centros": [{"value": c.intPTOCentroCostoKey, "label": f"{c.vchClave} - {c.vchNombre}"} for c in db.scalars(cc_q)],
        "cuentas": [{"value": c.intPTOCuentaContableKey, "label": f"{c.vchCuenta} - {c.vchNombre}"} for c in db.scalars(cta_q.order_by(m.PTOCuentaContable.vchCuenta))],
        "materiales": [{"value": x.intINVMaterialKey, "label": f"{x.vchClave} - {x.vchNombre}", "cuenta": x.intPTOCuentaContableLink,
                        "unidad": um.get(x.intGENUnidadMedidaLink)}
                       for x in db.scalars(select(m.INVMaterial).where(m.INVMaterial.bitActivo == True).order_by(m.INVMaterial.vchClave))],  # noqa: E712
        "servicios": [{"value": x.intCOMServicioKey, "label": f"{x.vchClave} - {x.vchNombre}", "cuenta": x.intPTOCuentaContableLink,
                       "unidad": um.get(x.intGENUnidadMedidaLink)}
                      for x in db.scalars(select(m.COMServicio).where(m.COMServicio.bitActivo == True).order_by(m.COMServicio.vchClave))],  # noqa: E712
    }


@router.get("/partidas-pendientes")
def partidas_pendientes(tipo: int | None = None, db: Session = Depends(get_db), _u=Depends(requiere("COM_ORDEN_COMPRA"))):
    """Partidas de requisiciones autorizadas con cantidad pendiente de ordenar (para generar OC)."""
    R, RD = m.COMMastRequisicion, m.COMDetRequisicion
    est = [estatus_id(db, "REQ", c) for c in ("AUTORIZADA", "PARCIAL")]
    q = (select(RD, R).join(R, R.intCOMMastRequisicionKey == RD.intCOMMastRequisicionLink)
         .where(R.intGENEstatusLink.in_(est), RD.bitActivo == True, RD.decCantidadOrdenada < RD.decCantidad)  # noqa: E712
         .order_by(R.intCOMMastRequisicionKey, RD.intPartida))
    if tipo:
        q = q.where(R.intCOMTipoCompraLink == tipo)
    e = _etiquetas(db)
    um = nombres(db, m.GENUnidadMedida, lambda o: o.vchClave)
    ctas = nombres(db, m.PTOCuentaContable, lambda o: f"{o.vchCuenta} - {o.vchNombre}")
    mats = nombres(db, m.INVMaterial, lambda o: f"{o.vchClave} - {o.vchNombre}")
    servs = nombres(db, m.COMServicio, lambda o: f"{o.vchClave} - {o.vchNombre}")
    salida = []
    for d, r in db.execute(q).all():
        salida.append({
            **d.to_dict(), "vchFolio": r.vchFolio, "intCOMMastRequisicionKey": r.intCOMMastRequisicionKey,
            "intCOMTipoCompraLink": r.intCOMTipoCompraLink, "intPTOCentroCostoLink": r.intPTOCentroCostoLink,
            "centro": e["cc"].get(r.intPTOCentroCostoLink), "unidad": um.get(d.intGENUnidadMedidaLink),
            "cuenta": ctas.get(d.intPTOCuentaContableLink),
            "articulo": mats.get(d.intINVMaterialLink) or servs.get(d.intCOMServicioLink),
            "decCantidadPendiente": Decimal(d.decCantidad) - Decimal(d.decCantidadOrdenada),
            "solicitante": e["usr"].get(r.intSEGUsuarioSolicitanteLink),
        })
    return salida


def acciones(db: Session, r: m.COMMastRequisicion, u: UsuarioSesion) -> list[str]:
    est = estatus_clave(db, r.intGENEstatusLink)
    cc = db.get(m.PTOCentroCosto, r.intPTOCentroCostoLink)
    responsable = cc is not None and cc.intSEGUsuarioResponsableLink == u.id
    salida = []
    if est == "PENDIENTE":
        if u.puede(V, "MODIFICAR"):
            salida += ["MODIFICAR", "COTIZACIONES"]
        if responsable and u.puede(V, "AUTORIZAR"):
            salida.append("AUTORIZAR")
        if responsable and u.puede(V, "RECHAZAR"):
            salida.append("RECHAZAR")
    if est in ("PENDIENTE", "AUTORIZADA") and u.puede(V, "CANCELAR"):
        salida.append("CANCELAR")
    if est in ("PENDIENTE", "AUTORIZADA", "PARCIAL") and u.puede(V, "MODIFICAR"):
        salida.append("SELECCIONAR_COTIZACION")
    return salida


@router.get("/{id}")
def obtener(id: int, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V))):
    r = db.get(m.COMMastRequisicion, id)
    if r is None:
        raise no_encontrado("Requisición")
    d = _encabezado(r, _etiquetas(db))
    um = nombres(db, m.GENUnidadMedida, lambda o: o.vchClave)
    ctas = nombres(db, m.PTOCuentaContable, lambda o: f"{o.vchCuenta} - {o.vchNombre}")
    mats = nombres(db, m.INVMaterial, lambda o: f"{o.vchClave} - {o.vchNombre}")
    servs = nombres(db, m.COMServicio, lambda o: f"{o.vchClave} - {o.vchNombre}")
    provs = nombres(db, m.COMMastProveedor, lambda o: o.vchRazonSocial)
    mon = nombres(db, m.GENMoneda, lambda o: o.vchClave)
    d["partidas"] = [{**p.to_dict(), "unidad": um.get(p.intGENUnidadMedidaLink), "cuenta": ctas.get(p.intPTOCuentaContableLink),
                      "articulo": mats.get(p.intINVMaterialLink) or servs.get(p.intCOMServicioLink)}
                     for p in db.scalars(select(m.COMDetRequisicion).where(
                         m.COMDetRequisicion.intCOMMastRequisicionLink == id, m.COMDetRequisicion.bitActivo == True)  # noqa: E712
                         .order_by(m.COMDetRequisicion.intPartida))]
    d["cotizaciones"] = [{**c.to_dict(), "proveedor": provs.get(c.intCOMMastProveedorLink), "moneda": mon.get(c.intGENMonedaLink),
                          "tieneArchivo": bool(c.vchArchivoNombre)}
                         for c in db.scalars(select(m.COMDetRequisicionCotizacion).where(
                             m.COMDetRequisicionCotizacion.intCOMMastRequisicionLink == id,
                             m.COMDetRequisicionCotizacion.bitActivo == True))]  # noqa: E712
    d["cotizacionesMinimas"] = int(parametro(db, "COM_COTIZACIONES_MINIMAS", "3"))
    d["historial"] = historial(db, "REQ", id)
    d["acciones"] = acciones(db, r, u)
    return d


# -------------------------------------------------------------- alta / edición
def _validar_y_armar(db: Session, datos: RequisicionIn, u: UsuarioSesion) -> tuple[list[m.COMDetRequisicion], Decimal]:
    if not datos.partidas:
        raise ErrorNegocio("La requisición debe tener al menos una partida")
    tipo = tipo_compra_clave(db, datos.intCOMTipoCompraLink)
    if not u.es_admin:
        asignado = db.scalars(select(m.PTOUsuarioCentroCosto).where(
            m.PTOUsuarioCentroCosto.intSEGUsuarioLink == u.id,
            m.PTOUsuarioCentroCosto.intPTOCentroCostoLink == datos.intPTOCentroCostoLink,
            m.PTOUsuarioCentroCosto.bitActivo == True)).first()  # noqa: E712
        if asignado is None:
            raise ErrorNegocio("El centro de costos no está asignado a su usuario")
        cuentas_usr = set(db.scalars(select(m.PTOUsuarioCuentaContable.intPTOCuentaContableLink).where(
            m.PTOUsuarioCuentaContable.intSEGUsuarioLink == u.id, m.PTOUsuarioCuentaContable.bitActivo == True)))  # noqa: E712
    partidas, total = [], Decimal(0)
    for i, p in enumerate(datos.partidas, start=1):
        if p.decCantidad <= 0:
            raise ErrorNegocio(f"Partida {i}: la cantidad debe ser mayor a cero")
        if p.decPrecioEstimado < 0:
            raise ErrorNegocio(f"Partida {i}: el precio no puede ser negativo")
        cta = db.get(m.PTOCuentaContable, p.intPTOCuentaContableLink)
        if cta is None or not cta.bitAfectable or not cta.bitActivo:
            raise ErrorNegocio(f"Partida {i}: la cuenta contable no es afectable")
        if not u.es_admin and cta.intPTOCuentaContableKey not in cuentas_usr:
            raise ErrorNegocio(f"Partida {i}: la cuenta {cta.vchCuenta} no está asignada a su usuario")
        unidad = p.intGENUnidadMedidaLink
        descripcion = (p.vchDescripcion or "").strip()
        if tipo == "MAT":
            mat = db.get(m.INVMaterial, p.intINVMaterialLink or 0)
            if mat is None or not mat.bitActivo:
                raise ErrorNegocio(f"Partida {i}: seleccione un material válido")
            unidad, descripcion = mat.intGENUnidadMedidaLink, descripcion or mat.vchNombre
            p.intCOMServicioLink = None
        else:
            srv = db.get(m.COMServicio, p.intCOMServicioLink or 0)
            if srv is None or not srv.bitActivo:
                raise ErrorNegocio(f"Partida {i}: seleccione un servicio válido")
            unidad, descripcion = srv.intGENUnidadMedidaLink, descripcion or srv.vchNombre
            p.intINVMaterialLink = None
        importe = redondear(p.decCantidad * p.decPrecioEstimado)
        total += importe
        partidas.append(m.COMDetRequisicion(
            intPartida=i, intINVMaterialLink=p.intINVMaterialLink, intCOMServicioLink=p.intCOMServicioLink,
            vchDescripcion=descripcion[:500], intGENUnidadMedidaLink=unidad, intPTOCuentaContableLink=cta.intPTOCuentaContableKey,
            decCantidad=p.decCantidad, decPrecioEstimado=p.decPrecioEstimado, decImporte=importe, decCantidadOrdenada=0,
        ))
    return partidas, total


@router.post("")
def crear(datos: RequisicionIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "ALTA"))):
    partidas, total = _validar_y_armar(db, datos, u)
    fecha = datos.dteFecha or date.today()
    tc = tipo_cambio(db, datos.intGENMonedaLink, fecha)
    advertencias = presupuesto.validar(db, fecha, necesidades_por_centro(
        (datos.intPTOCentroCostoLink, p.intPTOCuentaContableLink, p.decImporte * tc) for p in partidas))
    r = m.COMMastRequisicion(
        vchFolio=siguiente_folio(db, "REQ"), dteFecha=fecha, dteFechaRequerida=datos.dteFechaRequerida,
        intCOMTipoCompraLink=datos.intCOMTipoCompraLink, intCOMPrioridadLink=datos.intCOMPrioridadLink,
        intPTOCentroCostoLink=datos.intPTOCentroCostoLink, intGENUbicacionLink=datos.intGENUbicacionLink,
        intGENMonedaLink=datos.intGENMonedaLink, decTipoCambio=tc, intSEGUsuarioSolicitanteLink=u.id,
        vchJustificacion=datos.vchJustificacion, decTotal=total, intGENEstatusLink=estatus_id(db, "REQ", "PENDIENTE"),
    )
    db.add(r)
    db.flush()
    for p in partidas:
        p.intCOMMastRequisicionLink = r.intCOMMastRequisicionKey
        db.add(p)
    bitacora(db, "REQ", r.intCOMMastRequisicionKey, "ALTA", None, "PENDIENTE")
    db.commit()
    return {"id": r.intCOMMastRequisicionKey, "folio": r.vchFolio, "advertencias": advertencias}


@router.put("/{id}")
def modificar(id: int, datos: RequisicionIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "MODIFICAR"))):
    r = db.get(m.COMMastRequisicion, id)
    if r is None:
        raise no_encontrado("Requisición")
    if estatus_clave(db, r.intGENEstatusLink) != "PENDIENTE":
        raise ErrorNegocio("Solo se pueden modificar requisiciones en estatus Pendiente")
    partidas, total = _validar_y_armar(db, datos, u)
    tc = tipo_cambio(db, datos.intGENMonedaLink, r.dteFecha)
    advertencias = presupuesto.validar(db, r.dteFecha, necesidades_por_centro(
        (datos.intPTOCentroCostoLink, p.intPTOCuentaContableLink, p.decImporte * tc) for p in partidas), excluir_requisicion=id)
    r.dteFechaRequerida, r.intCOMTipoCompraLink = datos.dteFechaRequerida, datos.intCOMTipoCompraLink
    r.intCOMPrioridadLink, r.intPTOCentroCostoLink = datos.intCOMPrioridadLink, datos.intPTOCentroCostoLink
    r.intGENUbicacionLink, r.intGENMonedaLink, r.decTipoCambio = datos.intGENUbicacionLink, datos.intGENMonedaLink, tc
    r.vchJustificacion, r.decTotal = datos.vchJustificacion, total
    for viejo in db.scalars(select(m.COMDetRequisicion).where(m.COMDetRequisicion.intCOMMastRequisicionLink == id)):
        db.delete(viejo)
    db.flush()
    for p in partidas:
        p.intCOMMastRequisicionLink = id
        db.add(p)
    bitacora(db, "REQ", id, "MODIFICA")
    db.commit()
    return {"id": id, "folio": r.vchFolio, "advertencias": advertencias}


# -------------------------------------------------------------- flujo
def _requisicion_responsable(db: Session, id: int, u: UsuarioSesion) -> m.COMMastRequisicion:
    r = db.get(m.COMMastRequisicion, id)
    if r is None:
        raise no_encontrado("Requisición")
    if estatus_clave(db, r.intGENEstatusLink) != "PENDIENTE":
        raise ErrorNegocio("La requisición no está pendiente de autorización")
    cc = db.get(m.PTOCentroCosto, r.intPTOCentroCostoLink)
    if cc.intSEGUsuarioResponsableLink != u.id:
        raise ErrorNegocio("Solo el responsable del centro de costos puede autorizar o rechazar esta requisición")
    return r


@router.post("/{id}/autorizar")
def autorizar(id: int, datos: MotivoIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "AUTORIZAR"))):
    r = _requisicion_responsable(db, id, u)
    minimas = int(parametro(db, "COM_COTIZACIONES_MINIMAS", "3"))
    cotizaciones = db.scalars(select(m.COMDetRequisicionCotizacion).where(
        m.COMDetRequisicionCotizacion.intCOMMastRequisicionLink == id,
        m.COMDetRequisicionCotizacion.bitActivo == True)).all()  # noqa: E712
    if len(cotizaciones) < minimas:
        raise ErrorNegocio(f"La requisición requiere al menos {minimas} cotizaciones (tiene {len(cotizaciones)})")
    r.intSEGUsuarioAutorizaLink, r.dtmFechaAutoriza = u.id, datetime.now()
    cambiar_estatus(db, r, "REQ", "AUTORIZADA", "AUTORIZA", datos.motivo)
    db.commit()
    return {"ok": True}


@router.post("/{id}/rechazar")
def rechazar(id: int, datos: MotivoIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "RECHAZAR"))):
    if not datos.motivo:
        raise ErrorNegocio("Indique el motivo del rechazo")
    r = _requisicion_responsable(db, id, u)
    r.vchMotivoRechazo, r.intSEGUsuarioAutorizaLink, r.dtmFechaAutoriza = datos.motivo, u.id, datetime.now()
    cambiar_estatus(db, r, "REQ", "RECHAZADA", "RECHAZA", datos.motivo)
    db.commit()
    return {"ok": True}


@router.post("/{id}/cancelar")
def cancelar(id: int, datos: MotivoIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "CANCELAR"))):
    r = db.get(m.COMMastRequisicion, id)
    if r is None:
        raise no_encontrado("Requisición")
    if estatus_clave(db, r.intGENEstatusLink) not in ("PENDIENTE", "AUTORIZADA"):
        raise ErrorNegocio("Solo se pueden cancelar requisiciones Pendientes o Autorizadas sin órdenes de compra")
    if not datos.motivo:
        raise ErrorNegocio("Indique el motivo de la cancelación")
    cambiar_estatus(db, r, "REQ", "CANCELADA", "CANCELA", datos.motivo)
    db.commit()
    return {"ok": True}


# -------------------------------------------------------------- cotizaciones
@router.post("/{id}/cotizaciones")
async def agregar_cotizacion(
    id: int,
    intCOMMastProveedorLink: int = Form(...),
    dteFecha: date = Form(...),
    intGENMonedaLink: int = Form(...),
    decImporte: Decimal = Form(...),
    intDiasEntrega: int | None = Form(None),
    vchCondiciones: str | None = Form(None),
    archivo: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    u: UsuarioSesion = Depends(requiere(V, "MODIFICAR")),
):
    r = db.get(m.COMMastRequisicion, id)
    if r is None:
        raise no_encontrado("Requisición")
    if estatus_clave(db, r.intGENEstatusLink) != "PENDIENTE":
        raise ErrorNegocio("Solo se pueden agregar cotizaciones a requisiciones Pendientes")
    contenido = None
    if archivo is not None and archivo.filename:
        contenido = await archivo.read()
        if len(contenido) > settings.ARCHIVO_MAX_MB * 1024 * 1024:
            raise ErrorNegocio(f"El archivo excede {settings.ARCHIVO_MAX_MB} MB")
    if decImporte <= 0:
        raise ErrorNegocio("El importe debe ser mayor a cero")
    c = m.COMDetRequisicionCotizacion(
        intCOMMastRequisicionLink=id, intCOMMastProveedorLink=intCOMMastProveedorLink, dteFecha=dteFecha,
        intGENMonedaLink=intGENMonedaLink, decImporte=decImporte, intDiasEntrega=intDiasEntrega, vchCondiciones=vchCondiciones,
        vchArchivoNombre=archivo.filename if contenido is not None else None,
        vchArchivoTipo=archivo.content_type if contenido is not None else None, vbnArchivo=contenido,
    )
    db.add(c)
    db.flush()
    bitacora(db, "REQ", id, "COTIZACION", comentario=f"Cotización agregada (proveedor {intCOMMastProveedorLink})")
    db.commit()
    return {"id": c.intCOMDetRequisicionCotizacionKey}


@router.delete("/{id}/cotizaciones/{cid}")
def eliminar_cotizacion(id: int, cid: int, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "MODIFICAR"))):
    r = db.get(m.COMMastRequisicion, id)
    c = db.get(m.COMDetRequisicionCotizacion, cid)
    if r is None or c is None or c.intCOMMastRequisicionLink != id:
        raise no_encontrado("Cotización")
    if estatus_clave(db, r.intGENEstatusLink) != "PENDIENTE":
        raise ErrorNegocio("Solo se pueden eliminar cotizaciones de requisiciones Pendientes")
    c.bitActivo = False
    db.commit()
    return {"ok": True}


@router.post("/{id}/cotizaciones/{cid}/seleccionar")
def seleccionar_cotizacion(id: int, cid: int, db: Session = Depends(get_db), u: UsuarioSesion = Depends(requiere(V, "MODIFICAR"))):
    c = db.get(m.COMDetRequisicionCotizacion, cid)
    if c is None or c.intCOMMastRequisicionLink != id or not c.bitActivo:
        raise no_encontrado("Cotización")
    for otra in db.scalars(select(m.COMDetRequisicionCotizacion).where(m.COMDetRequisicionCotizacion.intCOMMastRequisicionLink == id)):
        otra.bitSeleccionada = otra.intCOMDetRequisicionCotizacionKey == cid
    bitacora(db, "REQ", id, "SELECCIONA_COTIZACION", comentario=f"Cotización {cid} seleccionada")
    db.commit()
    return {"ok": True}


@router.get("/{id}/cotizaciones/{cid}/archivo")
def descargar_cotizacion(id: int, cid: int, db: Session = Depends(get_db), u: UsuarioSesion = Depends(usuario_sesion)):
    if not (u.puede(V) or u.puede("COM_ORDEN_COMPRA")):
        validar(u, V, "CONSULTAR")
    c = db.get(m.COMDetRequisicionCotizacion, cid)
    if c is None or c.intCOMMastRequisicionLink != id or c.vbnArchivo is None:
        raise no_encontrado("Archivo")
    return Response(content=c.vbnArchivo, media_type=c.vchArchivoTipo or "application/octet-stream",
                    headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(c.vchArchivoNombre)}"})
