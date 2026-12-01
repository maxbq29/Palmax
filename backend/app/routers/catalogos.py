"""CRUD genérico para todos los catálogos registrados en app/catalogos.py."""
from datetime import date
from decimal import Decimal, InvalidOperation

from fastapi import APIRouter, Body, Depends, HTTPException, Request
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import models as m
from ..catalogos import CATALOGOS, Catalogo
from ..database import get_db
from ..deps import UsuarioSesion, usuario_sesion, validar
from ..errors import ErrorNegocio, no_encontrado

router = APIRouter(prefix="/api/catalogos", tags=["Catálogos"])


def obtener_catalogo(clave: str) -> Catalogo:
    cat = CATALOGOS.get(clave)
    if cat is None:
        raise HTTPException(404, f"Catálogo {clave} no existe")
    return cat


def etiquetas_ref(db: Session, clave_ref: str | None) -> dict[int, str]:
    if not clave_ref or clave_ref not in CATALOGOS:
        return {}
    cat = CATALOGOS[clave_ref]
    return {getattr(o, cat.pk): cat.etiqueta(o) for o in db.scalars(select(cat.modelo))}


def convertir(campo: dict, valor):
    if valor in ("", None):
        return None
    t = campo["tipo"]
    try:
        if t in ("select", "entero"):
            return int(valor)
        if t == "decimal":
            return Decimal(str(valor))
        if t == "fecha":
            return valor if isinstance(valor, date) else date.fromisoformat(str(valor)[:10])
        if t == "bool":
            return bool(valor) if not isinstance(valor, str) else valor.lower() in ("1", "true", "si", "sí")
        texto = str(valor).strip()
        if campo.get("max") and len(texto) > campo["max"]:
            raise ErrorNegocio(f"'{campo['etiqueta']}' admite máximo {campo['max']} caracteres")
        return texto
    except (ValueError, InvalidOperation):
        raise ErrorNegocio(f"Valor no válido para '{campo['etiqueta']}'")


# ------------------------------------------------------------------- reglas
def regla_moneda(db: Session, obj):
    if obj.bitMonedaBase:
        db.execute(
            update(m.GENMoneda).where(m.GENMoneda.intGENMonedaKey != (obj.intGENMonedaKey or 0)).values(bitMonedaBase=False)
        )


def regla_cuenta(db: Session, obj):
    if obj.intPTOCuentaContablePadreLink:
        if obj.intPTOCuentaContablePadreLink == obj.intPTOCuentaContableKey:
            raise ErrorNegocio("Una cuenta no puede ser su propia cuenta padre")
        padre = db.get(m.PTOCuentaContable, obj.intPTOCuentaContablePadreLink)
        obj.intNivel = (padre.intNivel or 1) + 1
    else:
        obj.intNivel = 1


def regla_nivel(db: Session, obj):
    if obj.decMontoMaximo is not None and obj.decMontoMaximo < obj.decMontoMinimo:
        raise ErrorNegocio("El monto máximo debe ser mayor o igual al monto mínimo")


REGLAS = {"GEN_MONEDA": regla_moneda, "PTO_CUENTA_CONTABLE": regla_cuenta, "COM_NIVEL_AUTORIZACION": regla_nivel}


def guardar(db: Session, cat: Catalogo, obj, datos: dict, nuevo: bool):
    for campo in cat.campos():
        nombre = campo["nombre"]
        if nombre not in datos:
            continue
        if not nuevo and campo["soloLecturaEdicion"]:
            continue
        setattr(obj, nombre, convertir(campo, datos[nombre]))
    for campo in cat.campos():
        if campo["requerido"] and getattr(obj, campo["nombre"]) is None:
            raise ErrorNegocio(f"El campo '{campo['etiqueta']}' es obligatorio")
    if "bitActivo" in datos:
        obj.bitActivo = bool(datos["bitActivo"])
    if nuevo:
        db.add(obj)
    try:
        db.flush()
        if cat.clave in REGLAS:
            REGLAS[cat.clave](db, obj)
        db.commit()
    except IntegrityError as e:
        db.rollback()
        texto = str(e.orig)
        if "UNIQUE" in texto.upper() or "duplicate" in texto.lower():
            raise ErrorNegocio("Ya existe un registro con esos datos (clave duplicada)")
        if "FOREIGN KEY" in texto.upper():
            raise ErrorNegocio("Alguno de los valores seleccionados no es válido")
        raise
    except Exception:
        db.rollback()
        raise
    db.refresh(obj)
    return obj.to_dict()


# ---------------------------------------------------------------- endpoints
@router.get("/{clave}/meta")
def meta(clave: str, u: UsuarioSesion = Depends(usuario_sesion)):
    cat = obtener_catalogo(clave)
    datos = cat.meta()
    datos["permisos"] = sorted(
        p for p in ("CONSULTAR", "ALTA", "MODIFICAR", "BAJA", "EXPORTAR") if u.puede(clave, p)
    )
    return datos


@router.get("/{clave}/opciones")
def opciones(clave: str, request: Request, db: Session = Depends(get_db), _u=Depends(usuario_sesion)):
    """Opciones {value, label} de registros activos para llenar selects. Acepta filtros ?columna=valor."""
    cat = obtener_catalogo(clave)
    q = select(cat.modelo).where(cat.modelo.bitActivo == True)  # noqa: E712
    columnas = cat.modelo.__table__.columns
    for k, v in request.query_params.items():
        if k in columnas and v != "":
            q = q.where(columnas[k] == v)
    q = q.order_by(*[columnas[c] for c in cat.orden])
    return [{"value": getattr(o, cat.pk), "label": cat.etiqueta(o)} for o in db.scalars(q)]


@router.get("/{clave}")
def listar(clave: str, inactivos: bool = False, db: Session = Depends(get_db), u=Depends(usuario_sesion)):
    cat = obtener_catalogo(clave)
    validar(u, clave, "CONSULTAR")
    q = select(cat.modelo)
    if not inactivos:
        q = q.where(cat.modelo.bitActivo == True)  # noqa: E712
    columnas = cat.modelo.__table__.columns
    q = q.order_by(*[columnas[c] for c in cat.orden])
    filas = [o.to_dict() for o in db.scalars(q)]
    for campo in cat.campos():
        if campo["tipo"] == "select":
            refs = etiquetas_ref(db, campo.get("ref"))
            for f in filas:
                f[campo["nombre"] + "__label"] = refs.get(f[campo["nombre"]], "")
    return filas


@router.get("/{clave}/{id}")
def obtener(clave: str, id: int, db: Session = Depends(get_db), u=Depends(usuario_sesion)):
    cat = obtener_catalogo(clave)
    validar(u, clave, "CONSULTAR")
    obj = db.get(cat.modelo, id)
    if obj is None:
        raise no_encontrado()
    return obj.to_dict()


@router.post("/{clave}")
def crear(clave: str, datos: dict = Body(...), db: Session = Depends(get_db), u=Depends(usuario_sesion)):
    cat = obtener_catalogo(clave)
    if not cat.crud:
        raise ErrorNegocio("Este catálogo se administra desde su propia ventana")
    validar(u, clave, "ALTA")
    return guardar(db, cat, cat.modelo(), datos, True)


@router.put("/{clave}/{id}")
def modificar(clave: str, id: int, datos: dict = Body(...), db: Session = Depends(get_db), u=Depends(usuario_sesion)):
    cat = obtener_catalogo(clave)
    if not cat.crud:
        raise ErrorNegocio("Este catálogo se administra desde su propia ventana")
    validar(u, clave, "MODIFICAR")
    obj = db.get(cat.modelo, id)
    if obj is None:
        raise no_encontrado()
    datos.pop("bitActivo", None)
    return guardar(db, cat, obj, datos, False)


@router.delete("/{clave}/{id}")
def baja(clave: str, id: int, db: Session = Depends(get_db), u=Depends(usuario_sesion)):
    """Baja lógica (bitActivo = 0)."""
    cat = obtener_catalogo(clave)
    if not cat.crud:
        raise ErrorNegocio("Este catálogo se administra desde su propia ventana")
    validar(u, clave, "BAJA")
    if cat.sistema:
        raise ErrorNegocio("Los registros de este catálogo son usados por el sistema y no pueden darse de baja")
    obj = db.get(cat.modelo, id)
    if obj is None:
        raise no_encontrado()
    obj.bitActivo = False
    db.commit()
    return {"ok": True}


@router.post("/{clave}/{id}/reactivar")
def reactivar(clave: str, id: int, db: Session = Depends(get_db), u=Depends(usuario_sesion)):
    cat = obtener_catalogo(clave)
    validar(u, clave, "BAJA")
    obj = db.get(cat.modelo, id)
    if obj is None:
        raise no_encontrado()
    obj.bitActivo = True
    db.commit()
    return {"ok": True}
