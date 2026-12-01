"""Módulo PTO - Presupuesto: cuentas contables, centros de costos y presupuesto."""
from sqlalchemy import UniqueConstraint

from .base import Auditoria, Base, bit, dec, entero, fk, pk, vch


class PTOCuentaContable(Auditoria, Base):
    __tablename__ = "PTOCuentaContable"
    intPTOCuentaContableKey = pk()
    vchCuenta = vch(30, False, unique=True)
    vchNombre = vch(150, False)
    intPTOCuentaContablePadreLink = fk("PTOCuentaContable.intPTOCuentaContableKey", nullable=True)
    intNivel = entero(False, 1)
    bitAfectable = bit(True)


class PTOCentroCosto(Auditoria, Base):
    __tablename__ = "PTOCentroCosto"
    intPTOCentroCostoKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(150, False)
    intSEGUsuarioResponsableLink = fk("SEGUsuario.intSEGUsuarioKey")
    intGENDepartamentoLink = fk("GENDepartamento.intGENDepartamentoKey", nullable=True)
    intGENUbicacionLink = fk("GENUbicacion.intGENUbicacionKey", nullable=True)


class PTOUsuarioCentroCosto(Auditoria, Base):
    __tablename__ = "PTOUsuarioCentroCosto"
    __table_args__ = (UniqueConstraint("intSEGUsuarioLink", "intPTOCentroCostoLink"),)
    intPTOUsuarioCentroCostoKey = pk()
    intSEGUsuarioLink = fk("SEGUsuario.intSEGUsuarioKey")
    intPTOCentroCostoLink = fk("PTOCentroCosto.intPTOCentroCostoKey")


class PTOUsuarioCuentaContable(Auditoria, Base):
    __tablename__ = "PTOUsuarioCuentaContable"
    __table_args__ = (UniqueConstraint("intSEGUsuarioLink", "intPTOCuentaContableLink"),)
    intPTOUsuarioCuentaContableKey = pk()
    intSEGUsuarioLink = fk("SEGUsuario.intSEGUsuarioKey")
    intPTOCuentaContableLink = fk("PTOCuentaContable.intPTOCuentaContableKey")


class PTOMastPresupuesto(Auditoria, Base):
    """Presupuesto anual por centro de costos y cuenta contable (moneda base)."""

    __tablename__ = "PTOMastPresupuesto"
    __table_args__ = (UniqueConstraint("intAnio", "intPTOCentroCostoLink", "intPTOCuentaContableLink"),)
    intPTOMastPresupuestoKey = pk()
    intAnio = entero(False)
    intPTOCentroCostoLink = fk("PTOCentroCosto.intPTOCentroCostoKey")
    intPTOCuentaContableLink = fk("PTOCuentaContable.intPTOCuentaContableKey")
    decMontoAnual = dec()
    vchComentario = vch(500)


class PTODetPresupuesto(Auditoria, Base):
    __tablename__ = "PTODetPresupuesto"
    __table_args__ = (UniqueConstraint("intPTOMastPresupuestoLink", "intMes"),)
    intPTODetPresupuestoKey = pk()
    intPTOMastPresupuestoLink = fk("PTOMastPresupuesto.intPTOMastPresupuestoKey")
    intMes = entero(False)
    decMonto = dec()
