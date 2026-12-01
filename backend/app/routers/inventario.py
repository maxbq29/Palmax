from datetime import date, datetime, time

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models as m
from ..database import get_db
from ..deps import requiere
from ..services.comun import nombres

router = APIRouter(prefix="/api/inventario", tags=["Inventario"])


@router.get("/existencias")
def existencias(almacen: int | None = None, material: int | None = None, con_existencia: bool = True,
                db: Session = Depends(get_db), _u=Depends(requiere("INV_EXISTENCIA"))):
    X = m.INVExistencia
    q = select(X)
    if almacen:
        q = q.where(X.intINVAlmacenLink == almacen)
    if material:
        q = q.where(X.intINVMaterialLink == material)
    if con_existencia:
        q = q.where(X.decCantidad != 0)
    alms = nombres(db, m.INVAlmacen, lambda o: f"{o.vchClave} - {o.vchNombre}")
    mats = {x.intINVMaterialKey: x for x in db.scalars(select(m.INVMaterial))}
    um = nombres(db, m.GENUnidadMedida, lambda o: o.vchClave)
    fam = nombres(db, m.INVFamiliaMaterial)
    salida = []
    for x in db.scalars(q):
        mat = mats[x.intINVMaterialLink]
        costo = (x.decImporte / x.decCantidad) if x.decCantidad else 0
        salida.append({**x.to_dict(), "almacen": alms.get(x.intINVAlmacenLink), "clave": mat.vchClave, "material": mat.vchNombre,
                       "familia": fam.get(mat.intINVFamiliaMaterialLink), "unidad": um.get(mat.intGENUnidadMedidaLink),
                       "decCostoPromedio": round(costo, 6), "decStockMinimo": mat.decStockMinimo,
                       "bajoMinimo": bool(mat.decStockMinimo and x.decCantidad < mat.decStockMinimo)})
    salida.sort(key=lambda r: (r["almacen"] or "", r["clave"]))
    return salida


@router.get("/capas")
def capas(almacen: int, material: int, solo_disponibles: bool = True, db: Session = Depends(get_db),
          _u=Depends(requiere("INV_EXISTENCIA"))):
    C = m.INVCapaInventario
    q = select(C).where(C.intINVAlmacenLink == almacen, C.intINVMaterialLink == material).order_by(C.dtmFecha, C.intINVCapaInventarioKey)
    if solo_disponibles:
        q = q.where(C.decCantidadDisponible > 0)
    folios = {d.intCOMDetEntradaKey: e.vchFolio for d, e in db.execute(
        select(m.COMDetEntrada, m.COMMastEntrada).join(m.COMMastEntrada, m.COMMastEntrada.intCOMMastEntradaKey == m.COMDetEntrada.intCOMMastEntradaLink))}
    return [{**c.to_dict(), "entrada": folios.get(c.intCOMDetEntradaLink)} for c in db.scalars(q)]


@router.get("/kardex")
def kardex(almacen: int | None = None, material: int | None = None, desde: date | None = None, hasta: date | None = None,
           db: Session = Depends(get_db), _u=Depends(requiere("INV_KARDEX"))):
    K = m.INVMovimiento
    q = select(K).order_by(K.dtmFecha, K.bigINVMovimientoKey)
    if almacen:
        q = q.where(K.intINVAlmacenLink == almacen)
    if material:
        q = q.where(K.intINVMaterialLink == material)
    if desde:
        q = q.where(K.dtmFecha >= datetime.combine(desde, time.min))
    if hasta:
        q = q.where(K.dtmFecha <= datetime.combine(hasta, time.max))
    alms = nombres(db, m.INVAlmacen, lambda o: o.vchClave)
    mats = nombres(db, m.INVMaterial, lambda o: f"{o.vchClave} - {o.vchNombre}")
    tipos = nombres(db, m.INVTipoMovimiento)
    return [{**k.to_dict(), "almacen": alms.get(k.intINVAlmacenLink), "material": mats.get(k.intINVMaterialLink),
             "tipo": tipos.get(k.intINVTipoMovimientoLink)} for k in db.scalars(q.limit(5000))]
