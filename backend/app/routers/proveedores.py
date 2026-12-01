from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import models as m
from ..database import get_db
from ..deps import requiere
from ..errors import ErrorNegocio, no_encontrado
from ..services.comun import nombres

router = APIRouter(prefix="/api/proveedores", tags=["Proveedores"])
V = "COM_PROVEEDOR"


class ContactoIn(BaseModel):
    vchNombre: str
    vchPuesto: str | None = None
    vchTelefono: str | None = None
    vchCorreo: str | None = None
    bitPrincipal: bool = False


class CuentaIn(BaseModel):
    intGENBancoLink: int
    intGENMonedaLink: int
    vchCuenta: str | None = None
    vchClabe: str | None = None
    vchSwift: str | None = None
    bitPrincipal: bool = False


class ProveedorIn(BaseModel):
    vchClave: str
    vchRazonSocial: str
    vchNombreComercial: str | None = None
    vchRFC: str
    intGENTipoProveedorLink: int
    intGENPaisLink: int
    intGENEstadoLink: int | None = None
    vchCiudad: str | None = None
    vchDireccion: str | None = None
    vchCodigoPostal: str | None = None
    vchTelefono: str | None = None
    vchCorreo: str | None = None
    intGENMonedaLink: int
    intGENCondicionPagoLink: int
    intGENFormaPagoLink: int | None = None
    vchObservaciones: str | None = None
    contactos: list[ContactoIn] = []
    cuentas: list[CuentaIn] = []


@router.get("")
def listar(inactivos: bool = False, db: Session = Depends(get_db), _u=Depends(requiere(V))):
    q = select(m.COMMastProveedor).order_by(m.COMMastProveedor.vchRazonSocial)
    if not inactivos:
        q = q.where(m.COMMastProveedor.bitActivo == True)  # noqa: E712
    tipos, paises = nombres(db, m.GENTipoProveedor), nombres(db, m.GENPais)
    monedas, cond = nombres(db, m.GENMoneda, lambda o: o.vchClave), nombres(db, m.GENCondicionPago)
    return [{**p.to_dict(), "intGENTipoProveedorLink__label": tipos.get(p.intGENTipoProveedorLink),
             "intGENPaisLink__label": paises.get(p.intGENPaisLink), "intGENMonedaLink__label": monedas.get(p.intGENMonedaLink),
             "intGENCondicionPagoLink__label": cond.get(p.intGENCondicionPagoLink)} for p in db.scalars(q)]


@router.get("/{id}")
def obtener(id: int, db: Session = Depends(get_db), _u=Depends(requiere(V))):
    p = db.get(m.COMMastProveedor, id)
    if p is None:
        raise no_encontrado("Proveedor")
    d = p.to_dict()
    d["contactos"] = [c.to_dict() for c in db.scalars(select(m.COMDetProveedorContacto).where(
        m.COMDetProveedorContacto.intCOMMastProveedorLink == id))]
    d["cuentas"] = [c.to_dict() for c in db.scalars(select(m.COMDetProveedorCuenta).where(
        m.COMDetProveedorCuenta.intCOMMastProveedorLink == id))]
    return d


def _guardar(db: Session, p: m.COMMastProveedor, datos: ProveedorIn, nuevo: bool):
    valores = datos.model_dump(exclude={"contactos", "cuentas"})
    for k, v in valores.items():
        setattr(p, k, v.strip() if isinstance(v, str) else v)
    if not p.vchClave or not p.vchRazonSocial or not p.vchRFC:
        raise ErrorNegocio("Clave, razón social y RFC son obligatorios")
    p.vchRFC = p.vchRFC.upper()
    for c in datos.cuentas:
        if c.vchClabe and (len(c.vchClabe) != 18 or not c.vchClabe.isdigit()):
            raise ErrorNegocio("La CLABE debe tener 18 dígitos")
    if nuevo:
        db.add(p)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise ErrorNegocio("Ya existe un proveedor con esa clave")
    pid = p.intCOMMastProveedorKey
    db.execute(delete(m.COMDetProveedorContacto).where(m.COMDetProveedorContacto.intCOMMastProveedorLink == pid))
    db.execute(delete(m.COMDetProveedorCuenta).where(m.COMDetProveedorCuenta.intCOMMastProveedorLink == pid))
    for c in datos.contactos:
        db.add(m.COMDetProveedorContacto(intCOMMastProveedorLink=pid, **c.model_dump()))
    for c in datos.cuentas:
        db.add(m.COMDetProveedorCuenta(intCOMMastProveedorLink=pid, **c.model_dump()))
    db.commit()
    return {"id": pid}


@router.post("")
def crear(datos: ProveedorIn, db: Session = Depends(get_db), _u=Depends(requiere(V, "ALTA"))):
    return _guardar(db, m.COMMastProveedor(), datos, True)


@router.put("/{id}")
def modificar(id: int, datos: ProveedorIn, db: Session = Depends(get_db), _u=Depends(requiere(V, "MODIFICAR"))):
    p = db.get(m.COMMastProveedor, id)
    if p is None:
        raise no_encontrado("Proveedor")
    return _guardar(db, p, datos, False)


@router.delete("/{id}")
def baja(id: int, db: Session = Depends(get_db), _u=Depends(requiere(V, "BAJA"))):
    p = db.get(m.COMMastProveedor, id)
    if p is None:
        raise no_encontrado("Proveedor")
    p.bitActivo = False
    db.commit()
    return {"ok": True}


@router.post("/{id}/reactivar")
def reactivar(id: int, db: Session = Depends(get_db), _u=Depends(requiere(V, "BAJA"))):
    p = db.get(m.COMMastProveedor, id)
    if p is None:
        raise no_encontrado("Proveedor")
    p.bitActivo = True
    db.commit()
    return {"ok": True}
