"""Tablero de inicio: pendientes de autorización del usuario y resumen de documentos."""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import models as m
from ..database import get_db
from ..deps import UsuarioSesion, usuario_sesion
from ..services import compras as svc
from ..services.comun import estatus_id, estatus_mapa, nombres

router = APIRouter(prefix="/api/inicio", tags=["Inicio"])


@router.get("")
def inicio(db: Session = Depends(get_db), u: UsuarioSesion = Depends(usuario_sesion)):
    provs = nombres(db, m.COMMastProveedor, lambda o: o.vchRazonSocial)
    usuarios = nombres(db, m.SEGUsuario)
    ccs = nombres(db, m.PTOCentroCosto, lambda o: f"{o.vchClave} - {o.vchNombre}")
    salida = {"requisicionesPorAutorizar": [], "ordenesPorAutorizar": [], "resumen": {}}

    if u.puede("COM_REQUISICION", "AUTORIZAR"):
        mis_cc = list(db.scalars(select(m.PTOCentroCosto.intPTOCentroCostoKey).where(
            m.PTOCentroCosto.intSEGUsuarioResponsableLink == u.id)))
        if mis_cc:
            R = m.COMMastRequisicion
            for r in db.scalars(select(R).where(R.intGENEstatusLink == estatus_id(db, "REQ", "PENDIENTE"),
                                                R.intPTOCentroCostoLink.in_(mis_cc)).order_by(R.dteFecha)):
                salida["requisicionesPorAutorizar"].append({
                    "id": r.intCOMMastRequisicionKey, "folio": r.vchFolio, "fecha": r.dteFecha, "total": r.decTotal,
                    "centro": ccs.get(r.intPTOCentroCostoLink), "solicitante": usuarios.get(r.intSEGUsuarioSolicitanteLink)})

    if u.puede("COM_ORDEN_COMPRA", "AUTORIZAR"):
        O = m.COMMastOrdenCompra
        for o in db.scalars(select(O).where(O.intGENEstatusLink == estatus_id(db, "OC", "PENDIENTE")).order_by(O.dteFecha)):
            pasos = svc.pasos_del_usuario(db, o.intCOMMastOrdenCompraKey, u.id)
            if pasos:
                nivel = db.get(m.COMNivelAutorizacion, pasos[0].intCOMNivelAutorizacionLink)
                salida["ordenesPorAutorizar"].append({
                    "id": o.intCOMMastOrdenCompraKey, "folio": o.vchFolio, "fecha": o.dteFecha, "total": o.decTotal,
                    "totalMonedaBase": o.decTotalMonedaBase, "proveedor": provs.get(o.intCOMMastProveedorLink), "nivel": nivel.vchNombre})

    for doc, modelo, ventana in (("REQ", m.COMMastRequisicion, "COM_REQUISICION"), ("OC", m.COMMastOrdenCompra, "COM_ORDEN_COMPRA")):
        if not u.puede(ventana):
            continue
        est = estatus_mapa(db, doc)
        conteo = db.execute(select(modelo.intGENEstatusLink, func.count()).where(modelo.bitActivo == True)  # noqa: E712
                            .group_by(modelo.intGENEstatusLink)).all()
        salida["resumen"][doc] = [{**est[k], "total": n} for k, n in conteo if k in est]
    return salida
