"""Módulo SEG - Seguridad: usuarios, perfiles, ventanas y permisos."""
from sqlalchemy import UniqueConstraint

from .base import Auditoria, Base, bit, entero, fechahora, fk, pk, vch


class SEGModulo(Auditoria, Base):
    __tablename__ = "SEGModulo"
    intSEGModuloKey = pk()
    vchClave = vch(10, False, unique=True)
    vchNombre = vch(100, False)
    vchIcono = vch(50)
    intOrden = entero(False, 0)


class SEGVentana(Auditoria, Base):
    __tablename__ = "SEGVentana"
    intSEGVentanaKey = pk()
    intSEGModuloLink = fk("SEGModulo.intSEGModuloKey")
    vchClave = vch(60, False, unique=True)
    vchNombre = vch(100, False)
    vchRuta = vch(150, False)
    vchIcono = vch(50)
    intOrden = entero(False, 0)
    bitMenu = bit(True)


class SEGPermiso(Auditoria, Base):
    __tablename__ = "SEGPermiso"
    intSEGPermisoKey = pk()
    vchClave = vch(30, False, unique=True)
    vchNombre = vch(100, False)
    bitEspecial = bit(False)
    intOrden = entero(False, 0)


class SEGVentanaPermiso(Auditoria, Base):
    """Permisos que aplican a cada ventana (estándar y especiales)."""

    __tablename__ = "SEGVentanaPermiso"
    __table_args__ = (UniqueConstraint("intSEGVentanaLink", "intSEGPermisoLink"),)
    intSEGVentanaPermisoKey = pk()
    intSEGVentanaLink = fk("SEGVentana.intSEGVentanaKey")
    intSEGPermisoLink = fk("SEGPermiso.intSEGPermisoKey")


class SEGPerfil(Auditoria, Base):
    __tablename__ = "SEGPerfil"
    intSEGPerfilKey = pk()
    vchClave = vch(30, False, unique=True)
    vchNombre = vch(100, False)
    vchDescripcion = vch(250)


class SEGPerfilPermiso(Auditoria, Base):
    """Permisos otorgados a un perfil por ventana."""

    __tablename__ = "SEGPerfilPermiso"
    __table_args__ = (UniqueConstraint("intSEGPerfilLink", "intSEGVentanaLink", "intSEGPermisoLink"),)
    intSEGPerfilPermisoKey = pk()
    intSEGPerfilLink = fk("SEGPerfil.intSEGPerfilKey")
    intSEGVentanaLink = fk("SEGVentana.intSEGVentanaKey")
    intSEGPermisoLink = fk("SEGPermiso.intSEGPermisoKey")


class SEGUsuario(Auditoria, Base):
    __tablename__ = "SEGUsuario"
    intSEGUsuarioKey = pk()
    vchUsuario = vch(50, False, unique=True)
    vchNombre = vch(150, False)
    vchCorreo = vch(150)
    vchContrasenaHash = vch(200, False)
    intGENDepartamentoLink = fk("GENDepartamento.intGENDepartamentoKey", nullable=True)
    bitCambiarContrasena = bit(False)
    dtmUltimoAcceso = fechahora()


class SEGUsuarioPerfil(Auditoria, Base):
    """Relación usuario - perfil (un perfil por usuario)."""

    __tablename__ = "SEGUsuarioPerfil"
    intSEGUsuarioPerfilKey = pk()
    intSEGUsuarioLink = fk("SEGUsuario.intSEGUsuarioKey", index=False)
    intSEGPerfilLink = fk("SEGPerfil.intSEGPerfilKey")
    __table_args__ = (UniqueConstraint("intSEGUsuarioLink"),)
