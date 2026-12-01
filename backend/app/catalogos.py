"""Registro de catálogos con CRUD genérico.

Los campos se infieren del modelo según el prefijo de la columna:
vch -> texto, int...Link -> select (catálogo referenciado), int -> entero,
dec -> decimal, dte -> fecha, bit -> booleano.
"""
import re
from dataclasses import dataclass, field
from typing import Callable

from sqlalchemy import Numeric, String

from . import models as m

ETIQUETAS = {
    "vchClave": "Clave",
    "vchNombre": "Nombre",
    "vchDescripcion": "Descripción",
    "vchSimbolo": "Símbolo",
    "bitMonedaBase": "Moneda base",
    "dteFecha": "Fecha",
    "decTipoCambio": "Tipo de cambio",
    "vchFuente": "Fuente",
    "vchClaveSAT": "Clave SAT",
    "intDiasCredito": "Días de crédito",
    "vchDireccion": "Dirección",
    "vchValor": "Valor",
    "vchDocumento": "Documento",
    "vchColor": "Color",
    "intOrden": "Orden",
    "vchPrefijo": "Prefijo",
    "intConsecutivo": "Consecutivo",
    "intLongitud": "Longitud",
    "vchIcono": "Ícono",
    "vchRuta": "Ruta",
    "bitMenu": "Visible en menú",
    "bitEspecial": "Especial",
    "vchCuenta": "Cuenta",
    "intNivel": "Nivel",
    "bitAfectable": "Afectable",
    "decStockMinimo": "Stock mínimo",
    "decStockMaximo": "Stock máximo",
    "bitInventariable": "Inventariable",
    "intNaturaleza": "Naturaleza (1 entrada / -1 salida)",
    "decMontoMinimo": "Monto mínimo (MXN)",
    "decMontoMaximo": "Monto máximo (MXN, vacío = sin límite)",
    "bitResponsableCentroCosto": "Autoriza responsable del centro de costos",
    "bitActivo": "Activo",
    "intGENMonedaLink": "Moneda",
    "intGENPaisLink": "País",
    "intGENEstadoLink": "Estado",
    "intGENTipoUbicacionLink": "Tipo de ubicación",
    "intGENUbicacionLink": "Ubicación",
    "intGENDepartamentoLink": "Departamento",
    "intGENUnidadMedidaLink": "Unidad de medida",
    "intSEGUsuarioLink": "Usuario",
    "intSEGUsuarioResponsableLink": "Responsable",
    "intSEGPerfilLink": "Perfil",
    "intSEGModuloLink": "Módulo",
    "intPTOCuentaContableLink": "Cuenta contable",
    "intPTOCuentaContablePadreLink": "Cuenta padre",
    "intPTOCentroCostoLink": "Centro de costos",
    "intINVFamiliaMaterialLink": "Familia",
    "intCOMNivelAutorizacionLink": "Nivel de autorización",
    "intGENCondicionPagoLink": "Condición de pago",
    "intGENFormaPagoLink": "Forma de pago",
    "intCOMMastProveedorLink": "Proveedor",
    "intCOMTipoCompraLink": "Tipo de compra",
    "intCOMPrioridadLink": "Prioridad",
    "intCOMDetRequisicionCotizacionLink": "Cotización seleccionada",
    "intGENTipoProveedorLink": "Tipo de proveedor",
    "intGENBancoLink": "Banco",
    "intINVAlmacenLink": "Almacén",
    "intINVMaterialLink": "Material",
    "intCOMServicioLink": "Servicio",
    "decCantidad": "Cantidad",
    "decPrecioUnitario": "Precio unitario",
    "decPrecioEstimado": "Precio estimado",
    "decImporte": "Importe",
    "vchRazonSocial": "Razón social",
    "vchRFC": "RFC",
    "vchUsuario": "Usuario",
}

AUDITORIA = {"bitActivo", "intSEGUsuarioCreaLink", "dtmFechaCrea", "intSEGUsuarioModificaLink", "dtmFechaModifica"}


def etiqueta_auto(nombre: str) -> str:
    base = re.sub(r"^(int|vch|dec|dte|dtm|bit|big)", "", nombre)
    base = re.sub(r"Link$", "", base)
    return re.sub(r"(?<!^)(?=[A-Z])", " ", base).capitalize()


@dataclass
class Catalogo:
    clave: str
    modelo: type
    titulo: str
    etiqueta: Callable[[object], str]
    orden: tuple[str, ...] = ("vchNombre",)
    lista: tuple[str, ...] | None = None  # columnas en la tabla (None = todas)
    sistema: bool = False  # catálogo usado por el sistema: clave no editable y sin bajas
    crud: bool = True  # False = solo fuente de opciones
    etiquetas: dict = field(default_factory=dict)

    @property
    def pk(self) -> str:
        return self.modelo.__table__.primary_key.columns.values()[0].key

    def campos(self) -> list[dict]:
        salida = []
        for col in self.modelo.__table__.columns:
            n = col.key
            if col.primary_key or n in AUDITORIA or n.startswith("vbn"):
                continue
            c = {
                "nombre": n,
                "etiqueta": self.etiquetas.get(n) or ETIQUETAS.get(n) or etiqueta_auto(n),
                "requerido": not col.nullable and col.server_default is None,
                "lista": self.lista is None or n in self.lista,
                "soloLecturaEdicion": self.sistema and n in ("vchClave", "vchDocumento"),
            }
            if n.startswith("int") and n.endswith("Link"):
                destino = list(col.foreign_keys)[0].column.table.name
                c["tipo"] = "select"
                c["ref"] = CATALOGO_POR_TABLA.get(destino)
            elif n.startswith("vch"):
                c["tipo"] = "texto"
                c["max"] = col.type.length if isinstance(col.type, String) else None
            elif n.startswith("dec"):
                c["tipo"] = "decimal"
                c["escala"] = col.type.scale if isinstance(col.type, Numeric) else 2
            elif n.startswith("int"):
                c["tipo"] = "entero"
            elif n.startswith("dte"):
                c["tipo"] = "fecha"
            elif n.startswith("bit"):
                c["tipo"] = "bool"
            else:
                c["tipo"] = "texto"
            salida.append(c)
        return salida

    def meta(self) -> dict:
        return {
            "clave": self.clave,
            "titulo": self.titulo,
            "pk": self.pk,
            "sistema": self.sistema,
            "campos": self.campos(),
        }


def cn(o) -> str:
    return f"{o.vchClave} - {o.vchNombre}"


def n(o) -> str:
    return o.vchNombre


CATALOGOS: dict[str, Catalogo] = {}


def registrar(*cats: Catalogo):
    for c in cats:
        CATALOGOS[c.clave] = c


registrar(
    # ---------------------------------------------------------------- GEN
    Catalogo("GEN_MONEDA", m.GENMoneda, "Monedas", cn, ("vchClave",)),
    Catalogo(
        "GEN_TIPO_CAMBIO", m.GENTipoCambio, "Tipos de cambio",
        lambda o: f"{o.dteFecha} {o.decTipoCambio}", ("dteFecha",),
    ),
    Catalogo("GEN_PAIS", m.GENPais, "Países", n),
    Catalogo("GEN_ESTADO", m.GENEstado, "Estados / Provincias", n),
    Catalogo("GEN_TIPO_PROVEEDOR", m.GENTipoProveedor, "Tipos de proveedor", n),
    Catalogo("GEN_UNIDAD_MEDIDA", m.GENUnidadMedida, "Unidades de medida", cn, ("vchClave",)),
    Catalogo("GEN_CONDICION_PAGO", m.GENCondicionPago, "Condiciones de pago", n, ("intDiasCredito",)),
    Catalogo("GEN_FORMA_PAGO", m.GENFormaPago, "Formas de pago", n),
    Catalogo("GEN_BANCO", m.GENBanco, "Bancos", n),
    Catalogo("GEN_DEPARTAMENTO", m.GENDepartamento, "Departamentos", n),
    Catalogo("GEN_TIPO_UBICACION", m.GENTipoUbicacion, "Tipos de ubicación", n),
    Catalogo("GEN_UBICACION", m.GENUbicacion, "Ubicaciones (plantas, plantaciones, oficinas)", cn, ("vchClave",)),
    Catalogo("GEN_PARAMETRO", m.GENParametro, "Parámetros del sistema", cn, ("vchClave",), sistema=True),
    Catalogo(
        "GEN_ESTATUS", m.GENEstatus, "Estatus de documentos", n, ("vchDocumento", "intOrden"), sistema=True,
        etiquetas={"vchDocumento": "Documento (REQ, OC, AUT, ENT)"},
    ),
    Catalogo("GEN_FOLIO", m.GENFolio, "Folios", n, ("vchDocumento",), sistema=True),
    # ---------------------------------------------------------------- SEG
    Catalogo("SEG_MODULO", m.SEGModulo, "Módulos", cn, ("intOrden",), sistema=True),
    Catalogo("SEG_VENTANA", m.SEGVentana, "Ventanas", n, ("intSEGModuloLink", "intOrden"), sistema=True),
    Catalogo("SEG_PERMISO", m.SEGPermiso, "Permisos", n, ("intOrden",), sistema=True),
    Catalogo("SEG_PERFIL", m.SEGPerfil, "Perfiles", n),
    Catalogo("SEG_USUARIO_PERFIL", m.SEGUsuarioPerfil, "Asignación de perfiles a usuarios",
             lambda o: str(o.intSEGUsuarioPerfilKey), ("intSEGUsuarioLink",)),
    Catalogo("SEG_USUARIO", m.SEGUsuario, "Usuarios", lambda o: f"{o.vchNombre} ({o.vchUsuario})", crud=False),
    # ---------------------------------------------------------------- PTO
    Catalogo(
        "PTO_CUENTA_CONTABLE", m.PTOCuentaContable, "Cuentas contables",
        lambda o: f"{o.vchCuenta} - {o.vchNombre}", ("vchCuenta",),
    ),
    Catalogo(
        "PTO_CENTRO_COSTO", m.PTOCentroCosto, "Centros de costos", cn, ("vchClave",),
    ),
    Catalogo("PTO_USUARIO_CENTRO_COSTO", m.PTOUsuarioCentroCosto, "Centros de costos por usuario",
             lambda o: str(o.intPTOUsuarioCentroCostoKey), ("intSEGUsuarioLink",)),
    Catalogo("PTO_USUARIO_CUENTA", m.PTOUsuarioCuentaContable, "Cuentas contables por usuario",
             lambda o: str(o.intPTOUsuarioCuentaContableKey), ("intSEGUsuarioLink",)),
    # ---------------------------------------------------------------- INV
    Catalogo("INV_FAMILIA_MATERIAL", m.INVFamiliaMaterial, "Familias de material", n),
    Catalogo("INV_MATERIAL", m.INVMaterial, "Materiales", cn, ("vchClave",),
             lista=("vchClave", "vchNombre", "intINVFamiliaMaterialLink", "intGENUnidadMedidaLink",
                    "intPTOCuentaContableLink", "decStockMinimo", "bitInventariable")),
    Catalogo("INV_ALMACEN", m.INVAlmacen, "Almacenes", cn, ("vchClave",)),
    Catalogo("INV_TIPO_MOVIMIENTO", m.INVTipoMovimiento, "Tipos de movimiento", n, sistema=True),
    # ---------------------------------------------------------------- COM
    Catalogo("COM_TIPO_COMPRA", m.COMTipoCompra, "Tipos de compra", cn, ("vchClave",), sistema=True),
    Catalogo("COM_PRIORIDAD", m.COMPrioridad, "Prioridades", n, ("intOrden",)),
    Catalogo("COM_SERVICIO", m.COMServicio, "Servicios", cn, ("vchClave",)),
    Catalogo(
        "COM_NIVEL_AUTORIZACION", m.COMNivelAutorizacion, "Niveles de autorización de OC", n, ("intOrden",),
    ),
    Catalogo(
        "COM_NIVEL_AUTORIZACION_USUARIO", m.COMNivelAutorizacionUsuario, "Autorizadores de OC por nivel",
        lambda o: str(o.intCOMNivelAutorizacionUsuarioKey), ("intCOMNivelAutorizacionLink",),
    ),
    Catalogo("COM_PROVEEDOR", m.COMMastProveedor, "Proveedores",
             lambda o: f"{o.vchClave} - {o.vchRazonSocial}", ("vchRazonSocial",), crud=False),
)

CATALOGO_POR_TABLA = {c.modelo.__tablename__: c.clave for c in CATALOGOS.values()}
