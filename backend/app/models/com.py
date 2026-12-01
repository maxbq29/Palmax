"""Módulo COM - Compras: proveedores, requisiciones, órdenes de compra y entradas."""
from sqlalchemy import UniqueConstraint

from .base import Auditoria, Base, binario, bit, dec, entero, fecha, fechahora, fk, pk, vch


class COMTipoCompra(Auditoria, Base):
    """MAT = Materiales, SER = Servicios."""

    __tablename__ = "COMTipoCompra"
    intCOMTipoCompraKey = pk()
    vchClave = vch(3, False, unique=True)
    vchNombre = vch(50, False)


class COMPrioridad(Auditoria, Base):
    __tablename__ = "COMPrioridad"
    intCOMPrioridadKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(50, False)
    intOrden = entero(False, 0)


class COMServicio(Auditoria, Base):
    __tablename__ = "COMServicio"
    intCOMServicioKey = pk()
    vchClave = vch(30, False, unique=True)
    vchNombre = vch(200, False)
    vchDescripcion = vch(500)
    intGENUnidadMedidaLink = fk("GENUnidadMedida.intGENUnidadMedidaKey")
    intPTOCuentaContableLink = fk("PTOCuentaContable.intPTOCuentaContableKey", nullable=True)


# ---------------------------------------------------------------- Proveedores
class COMMastProveedor(Auditoria, Base):
    __tablename__ = "COMMastProveedor"
    intCOMMastProveedorKey = pk()
    vchClave = vch(20, False, unique=True)
    vchRazonSocial = vch(250, False)
    vchNombreComercial = vch(250)
    vchRFC = vch(20, False)
    intGENTipoProveedorLink = fk("GENTipoProveedor.intGENTipoProveedorKey")
    intGENPaisLink = fk("GENPais.intGENPaisKey")
    intGENEstadoLink = fk("GENEstado.intGENEstadoKey", nullable=True)
    vchCiudad = vch(100)
    vchDireccion = vch(300)
    vchCodigoPostal = vch(10)
    vchTelefono = vch(30)
    vchCorreo = vch(150)
    intGENMonedaLink = fk("GENMoneda.intGENMonedaKey")
    intGENCondicionPagoLink = fk("GENCondicionPago.intGENCondicionPagoKey")
    intGENFormaPagoLink = fk("GENFormaPago.intGENFormaPagoKey", nullable=True)
    vchObservaciones = vch(500)


class COMDetProveedorContacto(Auditoria, Base):
    __tablename__ = "COMDetProveedorContacto"
    intCOMDetProveedorContactoKey = pk()
    intCOMMastProveedorLink = fk("COMMastProveedor.intCOMMastProveedorKey")
    vchNombre = vch(150, False)
    vchPuesto = vch(100)
    vchTelefono = vch(30)
    vchCorreo = vch(150)
    bitPrincipal = bit(False)


class COMDetProveedorCuenta(Auditoria, Base):
    __tablename__ = "COMDetProveedorCuenta"
    intCOMDetProveedorCuentaKey = pk()
    intCOMMastProveedorLink = fk("COMMastProveedor.intCOMMastProveedorKey")
    intGENBancoLink = fk("GENBanco.intGENBancoKey")
    intGENMonedaLink = fk("GENMoneda.intGENMonedaKey")
    vchCuenta = vch(30)
    vchClabe = vch(18)
    vchSwift = vch(15)
    bitPrincipal = bit(False)


# ------------------------------------------------- Configuración de autorización
class COMNivelAutorizacion(Auditoria, Base):
    """Niveles de autorización de OC por rango de monto (moneda base, total de la OC).

    bitResponsableCentroCosto = 1 -> autoriza el responsable de cada centro de costos de la OC.
    En otro caso autoriza cualquiera de los usuarios de COMNivelAutorizacionUsuario.
    """

    __tablename__ = "COMNivelAutorizacion"
    intCOMNivelAutorizacionKey = pk()
    vchClave = vch(20, False, unique=True)
    vchNombre = vch(100, False)
    intOrden = entero(False, 1)
    decMontoMinimo = dec(18, 2)
    decMontoMaximo = dec(18, 2, nullable=True, default=None)
    bitResponsableCentroCosto = bit(False)


class COMNivelAutorizacionUsuario(Auditoria, Base):
    __tablename__ = "COMNivelAutorizacionUsuario"
    __table_args__ = (UniqueConstraint("intCOMNivelAutorizacionLink", "intSEGUsuarioLink"),)
    intCOMNivelAutorizacionUsuarioKey = pk()
    intCOMNivelAutorizacionLink = fk("COMNivelAutorizacion.intCOMNivelAutorizacionKey")
    intSEGUsuarioLink = fk("SEGUsuario.intSEGUsuarioKey")


# ---------------------------------------------------------------- Requisiciones
class COMMastRequisicion(Auditoria, Base):
    __tablename__ = "COMMastRequisicion"
    intCOMMastRequisicionKey = pk()
    vchFolio = vch(20, False, unique=True)
    dteFecha = fecha(False)
    dteFechaRequerida = fecha()
    intCOMTipoCompraLink = fk("COMTipoCompra.intCOMTipoCompraKey")
    intCOMPrioridadLink = fk("COMPrioridad.intCOMPrioridadKey")
    intPTOCentroCostoLink = fk("PTOCentroCosto.intPTOCentroCostoKey")
    intGENUbicacionLink = fk("GENUbicacion.intGENUbicacionKey")
    intGENMonedaLink = fk("GENMoneda.intGENMonedaKey")
    decTipoCambio = dec(18, 6, default=1)
    intSEGUsuarioSolicitanteLink = fk("SEGUsuario.intSEGUsuarioKey")
    vchJustificacion = vch(1000)
    decTotal = dec()
    intGENEstatusLink = fk("GENEstatus.intGENEstatusKey")
    intSEGUsuarioAutorizaLink = fk("SEGUsuario.intSEGUsuarioKey", nullable=True)
    dtmFechaAutoriza = fechahora()
    vchMotivoRechazo = vch(500)


class COMDetRequisicion(Auditoria, Base):
    __tablename__ = "COMDetRequisicion"
    intCOMDetRequisicionKey = pk()
    intCOMMastRequisicionLink = fk("COMMastRequisicion.intCOMMastRequisicionKey")
    intPartida = entero(False)
    intINVMaterialLink = fk("INVMaterial.intINVMaterialKey", nullable=True)
    intCOMServicioLink = fk("COMServicio.intCOMServicioKey", nullable=True)
    vchDescripcion = vch(500)
    intGENUnidadMedidaLink = fk("GENUnidadMedida.intGENUnidadMedidaKey")
    intPTOCuentaContableLink = fk("PTOCuentaContable.intPTOCuentaContableKey")
    decCantidad = dec(18, 4)
    decPrecioEstimado = dec(18, 6)
    decImporte = dec(18, 2)
    decCantidadOrdenada = dec(18, 4)


class COMDetRequisicionCotizacion(Auditoria, Base):
    __tablename__ = "COMDetRequisicionCotizacion"
    intCOMDetRequisicionCotizacionKey = pk()
    intCOMMastRequisicionLink = fk("COMMastRequisicion.intCOMMastRequisicionKey")
    intCOMMastProveedorLink = fk("COMMastProveedor.intCOMMastProveedorKey")
    dteFecha = fecha(False)
    intGENMonedaLink = fk("GENMoneda.intGENMonedaKey")
    decImporte = dec(18, 2)
    intDiasEntrega = entero()
    vchCondiciones = vch(500)
    vchArchivoNombre = vch(255)
    vchArchivoTipo = vch(100)
    vbnArchivo = binario()
    bitSeleccionada = bit(False)


# ------------------------------------------------------------ Órdenes de compra
class COMMastOrdenCompra(Auditoria, Base):
    __tablename__ = "COMMastOrdenCompra"
    intCOMMastOrdenCompraKey = pk()
    vchFolio = vch(20, False, unique=True)
    dteFecha = fecha(False)
    dteFechaEntrega = fecha()
    intCOMTipoCompraLink = fk("COMTipoCompra.intCOMTipoCompraKey")
    intCOMMastProveedorLink = fk("COMMastProveedor.intCOMMastProveedorKey")
    intGENMonedaLink = fk("GENMoneda.intGENMonedaKey")
    decTipoCambio = dec(18, 6, default=1)
    intGENCondicionPagoLink = fk("GENCondicionPago.intGENCondicionPagoKey")
    intGENFormaPagoLink = fk("GENFormaPago.intGENFormaPagoKey", nullable=True)
    intGENUbicacionLink = fk("GENUbicacion.intGENUbicacionKey")
    intCOMDetRequisicionCotizacionLink = fk(
        "COMDetRequisicionCotizacion.intCOMDetRequisicionCotizacionKey", nullable=True
    )
    intSEGUsuarioCompradorLink = fk("SEGUsuario.intSEGUsuarioKey")
    vchObservaciones = vch(1000)
    decSubtotal = dec()
    decIVA = dec()
    decRetencionIVA = dec()
    decRetencionISR = dec()
    decTotal = dec()
    decTotalMonedaBase = dec()
    intGENEstatusLink = fk("GENEstatus.intGENEstatusKey")
    vchMotivoRechazo = vch(500)
    vchMotivoCancelacion = vch(500)


class COMDetOrdenCompra(Auditoria, Base):
    __tablename__ = "COMDetOrdenCompra"
    intCOMDetOrdenCompraKey = pk()
    intCOMMastOrdenCompraLink = fk("COMMastOrdenCompra.intCOMMastOrdenCompraKey")
    intPartida = entero(False)
    intCOMDetRequisicionLink = fk("COMDetRequisicion.intCOMDetRequisicionKey")
    intINVMaterialLink = fk("INVMaterial.intINVMaterialKey", nullable=True)
    intCOMServicioLink = fk("COMServicio.intCOMServicioKey", nullable=True)
    vchDescripcion = vch(500)
    intGENUnidadMedidaLink = fk("GENUnidadMedida.intGENUnidadMedidaKey")
    intPTOCentroCostoLink = fk("PTOCentroCosto.intPTOCentroCostoKey")
    intPTOCuentaContableLink = fk("PTOCuentaContable.intPTOCuentaContableKey")
    decCantidad = dec(18, 4)
    decPrecioUnitario = dec(18, 6)
    decSubtotal = dec()
    decTasaIVA = dec(9, 4)
    decIVA = dec()
    decTasaRetencionIVA = dec(9, 4)
    decRetencionIVA = dec()
    decTasaRetencionISR = dec(9, 4)
    decRetencionISR = dec()
    decTotal = dec()
    decCantidadRecibida = dec(18, 4)


class COMDetOrdenCompraAutorizacion(Auditoria, Base):
    """Pasos de autorización generados para cada OC según COMNivelAutorizacion."""

    __tablename__ = "COMDetOrdenCompraAutorizacion"
    intCOMDetOrdenCompraAutorizacionKey = pk()
    intCOMMastOrdenCompraLink = fk("COMMastOrdenCompra.intCOMMastOrdenCompraKey")
    intCOMNivelAutorizacionLink = fk("COMNivelAutorizacion.intCOMNivelAutorizacionKey")
    intOrden = entero(False, 1)
    intPTOCentroCostoLink = fk("PTOCentroCosto.intPTOCentroCostoKey", nullable=True)
    intGENEstatusLink = fk("GENEstatus.intGENEstatusKey")
    intSEGUsuarioAutorizaLink = fk("SEGUsuario.intSEGUsuarioKey", nullable=True)
    dtmFechaAutoriza = fechahora()
    vchComentario = vch(500)


# ------------------------------------------------------------------- Entradas
class COMMastEntrada(Auditoria, Base):
    """Entradas de almacén (MAT) y de servicio (SER)."""

    __tablename__ = "COMMastEntrada"
    intCOMMastEntradaKey = pk()
    vchFolio = vch(20, False, unique=True)
    dteFecha = fecha(False)
    intCOMTipoCompraLink = fk("COMTipoCompra.intCOMTipoCompraKey")
    intCOMMastOrdenCompraLink = fk("COMMastOrdenCompra.intCOMMastOrdenCompraKey")
    intINVAlmacenLink = fk("INVAlmacen.intINVAlmacenKey", nullable=True)
    vchFactura = vch(50)
    vchRemision = vch(50)
    vchObservaciones = vch(1000)
    decTipoCambio = dec(18, 6, default=1)
    decSubtotal = dec()
    decSubtotalMonedaBase = dec()
    intGENEstatusLink = fk("GENEstatus.intGENEstatusKey")
    vchMotivoCancelacion = vch(500)


class COMDetEntrada(Auditoria, Base):
    __tablename__ = "COMDetEntrada"
    intCOMDetEntradaKey = pk()
    intCOMMastEntradaLink = fk("COMMastEntrada.intCOMMastEntradaKey")
    intCOMDetOrdenCompraLink = fk("COMDetOrdenCompra.intCOMDetOrdenCompraKey")
    decCantidad = dec(18, 4)
    decPorcentajeAvance = dec(9, 4)
    decPrecioUnitario = dec(18, 6)
    decSubtotal = dec()
    decCostoUnitarioMonedaBase = dec(18, 6)
