"""Usuarios y matrices de permisos (ventana-permiso y perfil-permiso)."""
from fastapi import APIRouter, Body, Depends
from pydantic import BaseModel
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import models as m
from ..database import get_db
from ..deps import requiere
from ..errors import ErrorNegocio, no_encontrado
from ..security import hash_contrasena
from ..services.comun import nombres

router = APIRouter(prefix="/api/seguridad", tags=["Seguridad"])


class UsuarioIn(BaseModel):
    vchUsuario: str
    vchNombre: str
    vchCorreo: str | None = None
    intGENDepartamentoLink: int | None = None
    intSEGPerfilLink: int
    contrasena: str | None = None
    bitCambiarContrasena: bool = True
    centros: list[int] = []
    cuentas: list[int] = []


def _usuario_dict(db: Session, u: m.SEGUsuario, perfiles: dict, deptos: dict) -> dict:
    d = u.to_dict(excluir={"vchContrasenaHash"})
    up = db.scalars(select(m.SEGUsuarioPerfil).where(m.SEGUsuarioPerfil.intSEGUsuarioLink == u.intSEGUsuarioKey)).first()
    d["intSEGPerfilLink"] = up.intSEGPerfilLink if up else None
    d["intSEGPerfilLink__label"] = perfiles.get(d["intSEGPerfilLink"], "")
    d["intGENDepartamentoLink__label"] = deptos.get(u.intGENDepartamentoLink, "")
    return d


@router.get("/usuarios")
def listar_usuarios(inactivos: bool = False, db: Session = Depends(get_db), _u=Depends(requiere("SEG_USUARIO"))):
    q = select(m.SEGUsuario).order_by(m.SEGUsuario.vchNombre)
    if not inactivos:
        q = q.where(m.SEGUsuario.bitActivo == True)  # noqa: E712
    perfiles, deptos = nombres(db, m.SEGPerfil), nombres(db, m.GENDepartamento)
    return [_usuario_dict(db, u, perfiles, deptos) for u in db.scalars(q)]


@router.get("/usuarios/{id}")
def obtener_usuario(id: int, db: Session = Depends(get_db), _u=Depends(requiere("SEG_USUARIO"))):
    u = db.get(m.SEGUsuario, id)
    if u is None:
        raise no_encontrado("Usuario")
    d = _usuario_dict(db, u, nombres(db, m.SEGPerfil), nombres(db, m.GENDepartamento))
    d["centros"] = list(db.scalars(select(m.PTOUsuarioCentroCosto.intPTOCentroCostoLink).where(
        m.PTOUsuarioCentroCosto.intSEGUsuarioLink == id, m.PTOUsuarioCentroCosto.bitActivo == True)))  # noqa: E712
    d["cuentas"] = list(db.scalars(select(m.PTOUsuarioCuentaContable.intPTOCuentaContableLink).where(
        m.PTOUsuarioCuentaContable.intSEGUsuarioLink == id, m.PTOUsuarioCuentaContable.bitActivo == True)))  # noqa: E712
    return d


def _guardar_usuario(db: Session, u: m.SEGUsuario, datos: UsuarioIn, nuevo: bool):
    if not datos.vchUsuario.strip() or not datos.vchNombre.strip():
        raise ErrorNegocio("Usuario y nombre son obligatorios")
    u.vchUsuario = datos.vchUsuario.strip()
    u.vchNombre = datos.vchNombre.strip()
    u.vchCorreo = datos.vchCorreo or None
    u.intGENDepartamentoLink = datos.intGENDepartamentoLink
    u.bitCambiarContrasena = datos.bitCambiarContrasena
    if datos.contrasena:
        if len(datos.contrasena) < 8:
            raise ErrorNegocio("La contraseña debe tener al menos 8 caracteres")
        u.vchContrasenaHash = hash_contrasena(datos.contrasena)
    elif nuevo:
        raise ErrorNegocio("Indique la contraseña inicial")
    if nuevo:
        db.add(u)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise ErrorNegocio("Ya existe un usuario con ese nombre de usuario")
    uid = u.intSEGUsuarioKey
    up = db.scalars(select(m.SEGUsuarioPerfil).where(m.SEGUsuarioPerfil.intSEGUsuarioLink == uid)).first()
    if up is None:
        db.add(m.SEGUsuarioPerfil(intSEGUsuarioLink=uid, intSEGPerfilLink=datos.intSEGPerfilLink))
    else:
        up.intSEGPerfilLink = datos.intSEGPerfilLink
        up.bitActivo = True
    db.execute(delete(m.PTOUsuarioCentroCosto).where(m.PTOUsuarioCentroCosto.intSEGUsuarioLink == uid))
    db.execute(delete(m.PTOUsuarioCuentaContable).where(m.PTOUsuarioCuentaContable.intSEGUsuarioLink == uid))
    for cc in set(datos.centros):
        db.add(m.PTOUsuarioCentroCosto(intSEGUsuarioLink=uid, intPTOCentroCostoLink=cc))
    for cta in set(datos.cuentas):
        db.add(m.PTOUsuarioCuentaContable(intSEGUsuarioLink=uid, intPTOCuentaContableLink=cta))
    db.commit()
    return {"id": uid}


@router.post("/usuarios")
def crear_usuario(datos: UsuarioIn, db: Session = Depends(get_db), _u=Depends(requiere("SEG_USUARIO", "ALTA"))):
    return _guardar_usuario(db, m.SEGUsuario(), datos, True)


@router.put("/usuarios/{id}")
def modificar_usuario(id: int, datos: UsuarioIn, db: Session = Depends(get_db),
                      _u=Depends(requiere("SEG_USUARIO", "MODIFICAR"))):
    u = db.get(m.SEGUsuario, id)
    if u is None:
        raise no_encontrado("Usuario")
    return _guardar_usuario(db, u, datos, False)


@router.delete("/usuarios/{id}")
def baja_usuario(id: int, db: Session = Depends(get_db), u=Depends(requiere("SEG_USUARIO", "BAJA"))):
    if id == u.id:
        raise ErrorNegocio("No puede darse de baja a sí mismo")
    obj = db.get(m.SEGUsuario, id)
    if obj is None:
        raise no_encontrado("Usuario")
    obj.bitActivo = False
    db.commit()
    return {"ok": True}


@router.post("/usuarios/{id}/reactivar")
def reactivar_usuario(id: int, db: Session = Depends(get_db), _u=Depends(requiere("SEG_USUARIO", "BAJA"))):
    obj = db.get(m.SEGUsuario, id)
    if obj is None:
        raise no_encontrado("Usuario")
    obj.bitActivo = True
    db.commit()
    return {"ok": True}


# --------------------------------------------------------- matrices de permisos
def _ventanas(db: Session):
    modulos = nombres(db, m.SEGModulo)
    orden_mod = {x.intSEGModuloKey: x.intOrden for x in db.scalars(select(m.SEGModulo))}
    vs = db.scalars(select(m.SEGVentana).where(m.SEGVentana.bitActivo == True)).all()  # noqa: E712
    vs.sort(key=lambda v: (orden_mod.get(v.intSEGModuloLink, 0), v.intOrden))
    return vs, modulos


@router.get("/ventanas-permisos")
def ventanas_permisos(db: Session = Depends(get_db), _u=Depends(requiere("SEG_VENTANA_PERMISO"))):
    permisos = db.scalars(select(m.SEGPermiso).where(m.SEGPermiso.bitActivo == True).order_by(m.SEGPermiso.intOrden)).all()  # noqa: E712
    asignados: dict[int, list[int]] = {}
    for vp in db.scalars(select(m.SEGVentanaPermiso)):
        asignados.setdefault(vp.intSEGVentanaLink, []).append(vp.intSEGPermisoLink)
    vs, modulos = _ventanas(db)
    return {
        "permisos": [p.to_dict() for p in permisos],
        "ventanas": [{"id": v.intSEGVentanaKey, "clave": v.vchClave, "nombre": v.vchNombre,
                      "modulo": modulos.get(v.intSEGModuloLink), "asignados": asignados.get(v.intSEGVentanaKey, [])}
                     for v in vs],
    }


@router.put("/ventanas-permisos")
def guardar_ventanas_permisos(datos: dict[str, list[int]] = Body(...), db: Session = Depends(get_db),
                              _u=Depends(requiere("SEG_VENTANA_PERMISO", "MODIFICAR"))):
    for ventana_id, permisos in datos.items():
        vid = int(ventana_id)
        actuales = {vp.intSEGPermisoLink: vp for vp in db.scalars(
            select(m.SEGVentanaPermiso).where(m.SEGVentanaPermiso.intSEGVentanaLink == vid))}
        for pid in set(actuales) - set(permisos):
            db.delete(actuales[pid])
            db.execute(delete(m.SEGPerfilPermiso).where(
                m.SEGPerfilPermiso.intSEGVentanaLink == vid, m.SEGPerfilPermiso.intSEGPermisoLink == pid))
        for pid in set(permisos) - set(actuales):
            db.add(m.SEGVentanaPermiso(intSEGVentanaLink=vid, intSEGPermisoLink=pid))
    db.commit()
    return {"ok": True}


@router.get("/perfiles/{perfil_id}/permisos")
def permisos_perfil(perfil_id: int, db: Session = Depends(get_db), _u=Depends(requiere("SEG_PERFIL_PERMISO"))):
    if db.get(m.SEGPerfil, perfil_id) is None:
        raise no_encontrado("Perfil")
    permisos = {p.intSEGPermisoKey: p for p in db.scalars(select(m.SEGPermiso).where(m.SEGPermiso.bitActivo == True))}  # noqa: E712
    disponibles: dict[int, list[int]] = {}
    for vp in db.scalars(select(m.SEGVentanaPermiso)):
        if vp.intSEGPermisoLink in permisos:
            disponibles.setdefault(vp.intSEGVentanaLink, []).append(vp.intSEGPermisoLink)
    otorgados: dict[int, list[int]] = {}
    for pp in db.scalars(select(m.SEGPerfilPermiso).where(m.SEGPerfilPermiso.intSEGPerfilLink == perfil_id)):
        otorgados.setdefault(pp.intSEGVentanaLink, []).append(pp.intSEGPermisoLink)
    vs, modulos = _ventanas(db)
    return {
        "permisos": [p.to_dict() for p in sorted(permisos.values(), key=lambda p: p.intOrden)],
        "ventanas": [{"id": v.intSEGVentanaKey, "clave": v.vchClave, "nombre": v.vchNombre,
                      "modulo": modulos.get(v.intSEGModuloLink),
                      "disponibles": disponibles.get(v.intSEGVentanaKey, []),
                      "otorgados": otorgados.get(v.intSEGVentanaKey, [])} for v in vs],
    }


@router.put("/perfiles/{perfil_id}/permisos")
def guardar_permisos_perfil(perfil_id: int, datos: dict[str, list[int]] = Body(...), db: Session = Depends(get_db),
                            _u=Depends(requiere("SEG_PERFIL_PERMISO", "MODIFICAR"))):
    if db.get(m.SEGPerfil, perfil_id) is None:
        raise no_encontrado("Perfil")
    validos = {(vp.intSEGVentanaLink, vp.intSEGPermisoLink) for vp in db.scalars(select(m.SEGVentanaPermiso))}
    for ventana_id, permisos in datos.items():
        vid = int(ventana_id)
        db.execute(delete(m.SEGPerfilPermiso).where(
            m.SEGPerfilPermiso.intSEGPerfilLink == perfil_id, m.SEGPerfilPermiso.intSEGVentanaLink == vid))
        for pid in set(permisos):
            if (vid, pid) not in validos:
                raise ErrorNegocio("Se intentó otorgar un permiso que no aplica a la ventana")
            db.add(m.SEGPerfilPermiso(intSEGPerfilLink=perfil_id, intSEGVentanaLink=vid, intSEGPermisoLink=pid))
    db.commit()
    return {"ok": True}
