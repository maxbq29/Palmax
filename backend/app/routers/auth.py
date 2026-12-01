from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models as m
from ..database import get_db
from ..deps import UsuarioSesion, cargar_sesion, usuario_sesion
from ..errors import ErrorNegocio
from ..security import crear_token, hash_contrasena, verificar_contrasena

router = APIRouter(prefix="/api/auth", tags=["Autenticación"])


class LoginIn(BaseModel):
    usuario: str
    contrasena: str


class CambioContrasenaIn(BaseModel):
    actual: str
    nueva: str


def menu(db: Session, u: UsuarioSesion) -> list[dict]:
    modulos = db.scalars(select(m.SEGModulo).where(m.SEGModulo.bitActivo == True).order_by(m.SEGModulo.intOrden)).all()  # noqa: E712
    ventanas = db.scalars(select(m.SEGVentana).where(
        m.SEGVentana.bitActivo == True, m.SEGVentana.bitMenu == True).order_by(m.SEGVentana.intOrden)).all()  # noqa: E712
    salida = []
    for mod in modulos:
        items = [
            {"clave": v.vchClave, "nombre": v.vchNombre, "ruta": v.vchRuta, "icono": v.vchIcono}
            for v in ventanas if v.intSEGModuloLink == mod.intSEGModuloKey and u.puede(v.vchClave, "CONSULTAR")
        ]
        if items:
            salida.append({"clave": mod.vchClave, "nombre": mod.vchNombre, "icono": mod.vchIcono, "ventanas": items})
    return salida


def datos_sesion(db: Session, u: UsuarioSesion) -> dict:
    return {
        "id": u.id,
        "usuario": u.usuario,
        "nombre": u.nombre,
        "perfil": u.perfil_nombre,
        "perfilClave": u.perfil_clave,
        "esAdmin": u.es_admin,
        "cambiarContrasena": u.cambiar_contrasena,
        "permisos": {k: sorted(v) for k, v in u.permisos.items()},
        "menu": menu(db, u),
    }


@router.post("/login")
def login(datos: LoginIn, db: Session = Depends(get_db)):
    usuario = db.scalars(select(m.SEGUsuario).where(m.SEGUsuario.vchUsuario == datos.usuario.strip())).one_or_none()
    if usuario is None or not usuario.bitActivo or not verificar_contrasena(datos.contrasena, usuario.vchContrasenaHash):
        raise ErrorNegocio("Usuario o contraseña incorrectos", 401)
    db.info["usuario_id"] = usuario.intSEGUsuarioKey
    usuario.dtmUltimoAcceso = datetime.now()
    db.commit()
    sesion = cargar_sesion(db, usuario)
    if sesion.perfil_id is None:
        raise ErrorNegocio("El usuario no tiene un perfil asignado", 403)
    return {"token": crear_token(usuario.intSEGUsuarioKey), "cambiarContrasena": usuario.bitCambiarContrasena,
            "sesion": datos_sesion(db, sesion)}


@router.get("/me")
def me(db: Session = Depends(get_db), u: UsuarioSesion = Depends(usuario_sesion)):
    return datos_sesion(db, u)


@router.post("/cambiar-contrasena")
def cambiar_contrasena(datos: CambioContrasenaIn, db: Session = Depends(get_db), u: UsuarioSesion = Depends(usuario_sesion)):
    usuario = db.get(m.SEGUsuario, u.id)
    if not verificar_contrasena(datos.actual, usuario.vchContrasenaHash):
        raise ErrorNegocio("La contraseña actual no es correcta")
    if len(datos.nueva) < 8:
        raise ErrorNegocio("La nueva contraseña debe tener al menos 8 caracteres")
    usuario.vchContrasenaHash = hash_contrasena(datos.nueva)
    usuario.bitCambiarContrasena = False
    db.commit()
    return {"ok": True}
