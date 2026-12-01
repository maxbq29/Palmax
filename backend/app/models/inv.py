"""Módulo INV - Inventarios (valuación PEPS / FIFO)."""
from sqlalchemy import Index, UniqueConstraint

from .base import Auditoria, Base, big_pk, bit, dec, entero, fechahora, fk, pk, vch


class INVFamiliaMaterial(Auditoria, Base):
    __tablename__ = "INVFamiliaMaterial"
    intINVFamiliaMaterialKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(100, False)


class INVMaterial(Auditoria, Base):
    __tablename__ = "INVMaterial"
    intINVMaterialKey = pk()
    vchClave = vch(30, False, unique=True)
    vchNombre = vch(200, False)
    vchDescripcion = vch(500)
    intINVFamiliaMaterialLink = fk("INVFamiliaMaterial.intINVFamiliaMaterialKey")
    intGENUnidadMedidaLink = fk("GENUnidadMedida.intGENUnidadMedidaKey")
    intPTOCuentaContableLink = fk("PTOCuentaContable.intPTOCuentaContableKey", nullable=True)
    decStockMinimo = dec(18, 4)
    decStockMaximo = dec(18, 4)
    bitInventariable = bit(True)


class INVAlmacen(Auditoria, Base):
    __tablename__ = "INVAlmacen"
    intINVAlmacenKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(150, False)
    intGENUbicacionLink = fk("GENUbicacion.intGENUbicacionKey")
    intSEGUsuarioResponsableLink = fk("SEGUsuario.intSEGUsuarioKey", nullable=True)


class INVTipoMovimiento(Auditoria, Base):
    """Tipos de movimiento de inventario. intNaturaleza: 1 = entrada, -1 = salida."""

    __tablename__ = "INVTipoMovimiento"
    intINVTipoMovimientoKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(100, False)
    intNaturaleza = entero(False, 1)


class INVExistencia(Auditoria, Base):
    """Existencia consolidada por almacén y material."""

    __tablename__ = "INVExistencia"
    __table_args__ = (UniqueConstraint("intINVAlmacenLink", "intINVMaterialLink"),)
    intINVExistenciaKey = pk()
    intINVAlmacenLink = fk("INVAlmacen.intINVAlmacenKey")
    intINVMaterialLink = fk("INVMaterial.intINVMaterialKey")
    decCantidad = dec(18, 4)
    decImporte = dec(18, 2)
    dtmUltimoMovimiento = fechahora()


class INVCapaInventario(Auditoria, Base):
    """Capas PEPS: cada entrada genera una capa con su costo; las salidas consumen la más antigua."""

    __tablename__ = "INVCapaInventario"
    __table_args__ = (Index(None, "intINVAlmacenLink", "intINVMaterialLink", "dtmFecha"),)
    intINVCapaInventarioKey = pk()
    intINVAlmacenLink = fk("INVAlmacen.intINVAlmacenKey", index=False)
    intINVMaterialLink = fk("INVMaterial.intINVMaterialKey", index=False)
    dtmFecha = fechahora(False)
    decCantidadOriginal = dec(18, 4)
    decCantidadDisponible = dec(18, 4)
    decCostoUnitario = dec(18, 6)
    intCOMDetEntradaLink = fk("COMDetEntrada.intCOMDetEntradaKey", nullable=True)


class INVMovimiento(Auditoria, Base):
    """Kardex de inventario."""

    __tablename__ = "INVMovimiento"
    __table_args__ = (Index(None, "intINVAlmacenLink", "intINVMaterialLink", "dtmFecha"),)
    bigINVMovimientoKey = big_pk()
    intINVAlmacenLink = fk("INVAlmacen.intINVAlmacenKey", index=False)
    intINVMaterialLink = fk("INVMaterial.intINVMaterialKey", index=False)
    intINVTipoMovimientoLink = fk("INVTipoMovimiento.intINVTipoMovimientoKey")
    intINVCapaInventarioLink = fk("INVCapaInventario.intINVCapaInventarioKey", nullable=True)
    dtmFecha = fechahora(False)
    decCantidad = dec(18, 4)
    decCostoUnitario = dec(18, 6)
    decImporte = dec(18, 2)
    decExistenciaResultante = dec(18, 4)
    vchDocumento = vch(10)
    intDocumentoLink = entero()
    vchFolioDocumento = vch(20)
