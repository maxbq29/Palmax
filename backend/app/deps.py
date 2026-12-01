"""Dependencias: usuario autenticado y validación de permisos por ventana."""
from dataclasses import dataclass, field

from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .models import SEGPerfil, SEGPerfilPermiso, SEGPermiso, SEGUsuario, SEGUsuarioPerfil, SEGVentana
from .security import leer_token

PERFIL_ADMIN = "ADMIN"


@dataclass
class UsuarioSesion:
    id: int
    usuario: str
    nombre: str
    perfil_id: int | None
    perfil_clave: str | None
    perfil_nombre: str | None
    cambiar_contrasena: bool = False
    permisos: dict[str, set[str]] = field(default_factory=dict)

    @property
    def es_admin(self) -> bool:
        return self.perfil_clave == PERFIL_ADMIN

    def puede(self, ventana: str, permiso: str = "CONSULTAR") -> bool:
        return self.es_admin or permiso in self.permisos.get(ventana, set())


def cargar_permisos(db: Session, perfil_id: int | None) -> dict[str, set[str]]:
    if not perfil_id:
        return {}
    filas = db.execute(
        select(SEGVentana.vchClave, SEGPermiso.vchClave)
        .join(SEGPerfilPermiso, SEGPerfilPermiso.intSEGVentanaLink == SEGVentana.intSEGVentanaKey)
        .join(SEGPermiso, SEGPermiso.intSEGPermisoKey == SEGPerfilPermiso.intSEGPermisoLink)
        .where(
            SEGPerfilPermiso.intSEGPerfilLink == perfil_id,
            SEGPerfilPermiso.bitActivo == True,  # noqa: E712
            SEGVentana.bitActivo == True,  # noqa: E712
            SEGPermiso.bitActivo == True,  # noqa: E712
        )
    ).all()
    permisos: dict[str, set[str]] = {}
    for ventana, permiso in filas:
        permisos.setdefault(ventana, set()).add(permiso)
    return permisos


def cargar_sesion(db: Session, usuario: SEGUsuario) -> UsuarioSesion:
    fila = db.execute(
        select(SEGPerfil)
        .join(SEGUsuarioPerfil, SEGUsuarioPerfil.intSEGPerfilLink == SEGPerfil.intSEGPerfilKey)
        .where(
            SEGUsuarioPerfil.intSEGUsuarioLink == usuario.intSEGUsuarioKey,
            SEGUsuarioPerfil.bitActivo == True,  # noqa: E712
            SEGPerfil.bitActivo == True,  # noqa: E712
        )
    ).scalar_one_or_none()
    return UsuarioSesion(
        id=usuario.intSEGUsuarioKey,
        usuario=usuario.vchUsuario,
        nombre=usuario.vchNombre,
        perfil_id=fila.intSEGPerfilKey if fila else None,
        perfil_clave=fila.vchClave if fila else None,
        perfil_nombre=fila.vchNombre if fila else None,
        cambiar_contrasena=bool(usuario.bitCambiarContrasena),
        permisos=cargar_permisos(db, fila.intSEGPerfilKey if fila else None),
    )


def usuario_sesion(request: Request, db: Session = Depends(get_db)) -> UsuarioSesion:
    auth = request.headers.get("Authorization", "")
    token = auth[7:] if auth.lower().startswith("bearer ") else None
    uid = leer_token(token) if token else None
    if uid is None:
        raise HTTPException(status_code=401, detail="Sesión no válida o expirada")
    usuario = db.get(SEGUsuario, uid)
    if usuario is None or not usuario.bitActivo:
        raise HTTPException(status_code=401, detail="Usuario inactivo")
    db.info["usuario_id"] = uid
    return cargar_sesion(db, usuario)


def requiere(ventana: str, permiso: str = "CONSULTAR"):
    """Dependencia que valida que el usuario tenga el permiso en la ventana."""

    def _dep(u: UsuarioSesion = Depends(usuario_sesion)) -> UsuarioSesion:
        if not u.puede(ventana, permiso):
            raise HTTPException(status_code=403, detail=f"Sin permiso '{permiso}' en la ventana {ventana}")
        return u

    return _dep


def validar(u: UsuarioSesion, ventana: str, permiso: str):
    if not u.puede(ventana, permiso):
        raise HTTPException(status_code=403, detail=f"Sin permiso '{permiso}' en la ventana {ventana}")
