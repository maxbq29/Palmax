"""Módulo GEN - Catálogos generales."""
from sqlalchemy import Index, UniqueConstraint

from .base import Auditoria, Base, big_pk, bit, dec, entero, fecha, fechahora, fk, pk, vch  # noqa: F401


class GENMoneda(Auditoria, Base):
    __tablename__ = "GENMoneda"
    intGENMonedaKey = pk()
    vchClave = vch(3, False, unique=True)
    vchNombre = vch(50, False)
    vchSimbolo = vch(5, False)
    bitMonedaBase = bit(False)


class GENTipoCambio(Auditoria, Base):
    __tablename__ = "GENTipoCambio"
    __table_args__ = (UniqueConstraint("intGENMonedaLink", "dteFecha"),)
    intGENTipoCambioKey = pk()
    intGENMonedaLink = fk("GENMoneda.intGENMonedaKey")
    dteFecha = fecha(False)
    decTipoCambio = dec(18, 6)
    vchFuente = vch(50)


class GENPais(Auditoria, Base):
    __tablename__ = "GENPais"
    intGENPaisKey = pk()
    vchClave = vch(3, False, unique=True)
    vchNombre = vch(100, False)


class GENEstado(Auditoria, Base):
    __tablename__ = "GENEstado"
    __table_args__ = (UniqueConstraint("intGENPaisLink", "vchClave"),)
    intGENEstadoKey = pk()
    intGENPaisLink = fk("GENPais.intGENPaisKey")
    vchClave = vch(10, False)
    vchNombre = vch(100, False)


class GENTipoProveedor(Auditoria, Base):
    __tablename__ = "GENTipoProveedor"
    intGENTipoProveedorKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(100, False)


class GENUnidadMedida(Auditoria, Base):
    __tablename__ = "GENUnidadMedida"
    intGENUnidadMedidaKey = pk()
    vchClave = vch(10, False, unique=True)
    vchNombre = vch(100, False)
    vchClaveSAT = vch(10)


class GENCondicionPago(Auditoria, Base):
    __tablename__ = "GENCondicionPago"
    intGENCondicionPagoKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(100, False)
    intDiasCredito = entero(False, 0)


class GENFormaPago(Auditoria, Base):
    __tablename__ = "GENFormaPago"
    intGENFormaPagoKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(100, False)


class GENBanco(Auditoria, Base):
    __tablename__ = "GENBanco"
    intGENBancoKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(150, False)


class GENDepartamento(Auditoria, Base):
    __tablename__ = "GENDepartamento"
    intGENDepartamentoKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(100, False)


class GENTipoUbicacion(Auditoria, Base):
    __tablename__ = "GENTipoUbicacion"
    intGENTipoUbicacionKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(100, False)


class GENUbicacion(Auditoria, Base):
    """Plantas extractoras, plantaciones, oficinas, bodegas..."""

    __tablename__ = "GENUbicacion"
    intGENUbicacionKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(150, False)
    intGENTipoUbicacionLink = fk("GENTipoUbicacion.intGENTipoUbicacionKey")
    intGENEstadoLink = fk("GENEstado.intGENEstadoKey", nullable=True)
    vchDireccion = vch(300)


class GENParametro(Auditoria, Base):
    __tablename__ = "GENParametro"
    intGENParametroKey = pk()
    vchClave = vch(50, False, unique=True)
    vchNombre = vch(150, False)
    vchValor = vch(250, False)
    vchDescripcion = vch(500)


class GENEstatus(Auditoria, Base):
    """Estatus de documentos. vchDocumento: REQ, OC, AUT, ENT."""

    __tablename__ = "GENEstatus"
    __table_args__ = (UniqueConstraint("vchDocumento", "vchClave"),)
    intGENEstatusKey = pk()
    vchDocumento = vch(10, False)
    vchClave = vch(20, False)
    vchNombre = vch(50, False)
    vchColor = vch(20)
    intOrden = entero(False, 0)


class GENFolio(Auditoria, Base):
    __tablename__ = "GENFolio"
    intGENFolioKey = pk()
    vchDocumento = vch(10, False, unique=True)
    vchNombre = vch(100, False)
    vchPrefijo = vch(10, False)
    intConsecutivo = entero(False, 0)
    intLongitud = entero(False, 6)


class GENBitacora(Base):
    """Bitácora de acciones sobre documentos (cambios de estatus, autorizaciones...)."""

    __tablename__ = "GENBitacora"
    __table_args__ = (Index(None, "vchDocumento", "intDocumentoLink"),)
    bigGENBitacoraKey = big_pk()
    vchDocumento = vch(10, False)
    intDocumentoLink = entero(False)
    vchAccion = vch(30, False)
    vchEstatusAnterior = vch(20)
    vchEstatusNuevo = vch(20)
    vchComentario = vch(1000)
    intSEGUsuarioLink = fk("SEGUsuario.intSEGUsuarioKey", nullable=True, index=False)
    dtmFecha = fechahora(False)
