from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import models as m
from ..security import hash_contrasena
from . import datos as d


def _feriados_bancarios_nov_2026() -> set[date]:
    return {date(2026, 11, 2), date(2026, 11, 16)}  # Día de muertos (bancos) y Revolución (tercer lunes)


def tipos_cambio_noviembre_2026() -> list[tuple[date, Decimal]]:
    """Tipos de cambio ESTIMADOS para noviembre 2026 (días hábiles bancarios).

    Son valores de referencia para pruebas; reemplácelos por el FIX oficial con
    el botón "Importar de Banxico" (requiere BANXICO_TOKEN) o capturándolos en el catálogo.
    """
    salida, valor = [], Decimal("18.4210")
    variaciones = [Decimal(x) for x in ("0.0312", "-0.0457", "0.0201", "-0.0136", "0.0389", "-0.0244", "0.0118", "-0.0325",
                                         "0.0276", "-0.0091", "0.0154", "-0.0402", "0.0233", "0.0067", "-0.0188", "0.0291",
                                         "-0.0129", "0.0175", "-0.0263", "0.0098", "0.0142")]
    dia, i = date(2026, 11, 1), 0
    while dia.month == 11:
        if dia.weekday() < 5 and dia not in _feriados_bancarios_nov_2026():
            valor = (valor + variaciones[i % len(variaciones)]).quantize(Decimal("0.0001"))
            salida.append((dia, valor))
            i += 1
        dia += timedelta(days=1)
    return salida


def cargar(db: Session) -> bool:
    if db.scalar(select(func.count()).select_from(m.SEGModulo)):
        return False

    def add(obj):
        db.add(obj)
        db.flush()
        return obj

    # ------------------------------------------------------------ seguridad base
    modulos = {c: add(m.SEGModulo(vchClave=c, vchNombre=n, vchIcono=i, intOrden=o)).intSEGModuloKey for c, n, i, o in d.MODULOS}
    permisos = {c: add(m.SEGPermiso(vchClave=c, vchNombre=n, bitEspecial=e, intOrden=o)).intSEGPermisoKey for c, n, e, o in d.PERMISOS}
    ventanas = {}
    for mod, clave, nombre, ruta, orden, perms in d.VENTANAS:
        v = add(m.SEGVentana(intSEGModuloLink=modulos[mod], vchClave=clave, vchNombre=nombre, vchRuta=ruta, intOrden=orden))
        ventanas[clave] = v.intSEGVentanaKey
        for p in perms:
            db.add(m.SEGVentanaPermiso(intSEGVentanaLink=v.intSEGVentanaKey, intSEGPermisoLink=permisos[p]))
    aplicables = {(clave, p) for _, clave, _, _, _, perms in d.VENTANAS for p in perms}
    perfiles = {}
    for clave, (nombre, desc, grants) in d.PERFILES.items():
        pf = add(m.SEGPerfil(vchClave=clave, vchNombre=nombre, vchDescripcion=desc))
        perfiles[clave] = pf.intSEGPerfilKey
        otorgar = grants
        if clave == "ADMIN":  # el administrador recibe todo explícitamente (además del acceso total por código)
            otorgar = {}
            for v, p in aplicables:
                otorgar.setdefault(v, []).append(p)
        for v, ps in otorgar.items():
            for p in set(ps):
                if (v, p) in aplicables:
                    db.add(m.SEGPerfilPermiso(intSEGPerfilLink=pf.intSEGPerfilKey, intSEGVentanaLink=ventanas[v], intSEGPermisoLink=permisos[p]))

    deptos = {c: add(m.GENDepartamento(vchClave=c, vchNombre=n)).intGENDepartamentoKey for c, n in d.DEPARTAMENTOS}
    usuarios = {}
    hash_demo = hash_contrasena(d.CONTRASENA_DEMO)
    for usr, nombre, correo, depto, perfil in d.USUARIOS:
        u = add(m.SEGUsuario(vchUsuario=usr, vchNombre=nombre, vchCorreo=correo, intGENDepartamentoLink=deptos[depto],
                             vchContrasenaHash=hash_demo))
        usuarios[usr] = u.intSEGUsuarioKey
        db.add(m.SEGUsuarioPerfil(intSEGUsuarioLink=u.intSEGUsuarioKey, intSEGPerfilLink=perfiles[perfil]))

    # ------------------------------------------------------------ catálogos GEN
    mxn = add(m.GENMoneda(vchClave="MXN", vchNombre="Peso mexicano", vchSimbolo="$", bitMonedaBase=True))
    usd = add(m.GENMoneda(vchClave="USD", vchNombre="Dólar estadounidense", vchSimbolo="US$"))
    for f, v in tipos_cambio_noviembre_2026():
        db.add(m.GENTipoCambio(intGENMonedaLink=usd.intGENMonedaKey, dteFecha=f, decTipoCambio=v, vchFuente="ESTIMADO"))
    paises = {c: add(m.GENPais(vchClave=c, vchNombre=n)).intGENPaisKey for c, n in d.PAISES}
    estados = {c: add(m.GENEstado(intGENPaisLink=paises["MEX"], vchClave=c, vchNombre=n)).intGENEstadoKey for c, n in d.ESTADOS_MX}
    tipos_prov = {c: add(m.GENTipoProveedor(vchClave=c, vchNombre=n)).intGENTipoProveedorKey for c, n in d.TIPOS_PROVEEDOR}
    unidades = {c: add(m.GENUnidadMedida(vchClave=c, vchNombre=n, vchClaveSAT=s)).intGENUnidadMedidaKey for c, n, s in d.UNIDADES}
    condiciones = {c: add(m.GENCondicionPago(vchClave=c, vchNombre=n, intDiasCredito=x)).intGENCondicionPagoKey for c, n, x in d.CONDICIONES_PAGO}
    formas = {c: add(m.GENFormaPago(vchClave=c, vchNombre=n)).intGENFormaPagoKey for c, n in d.FORMAS_PAGO}
    bancos = {c: add(m.GENBanco(vchClave=c, vchNombre=n)).intGENBancoKey for c, n in d.BANCOS}
    tipos_ubi = {c: add(m.GENTipoUbicacion(vchClave=c, vchNombre=n)).intGENTipoUbicacionKey for c, n in d.TIPOS_UBICACION}
    ubicaciones = {c: add(m.GENUbicacion(vchClave=c, vchNombre=n, intGENTipoUbicacionLink=tipos_ubi[t], intGENEstadoLink=estados[e],
                                         vchDireccion=dir_)).intGENUbicacionKey for c, n, t, e, dir_ in d.UBICACIONES}
    for c, n, v, desc in d.PARAMETROS:
        db.add(m.GENParametro(vchClave=c, vchNombre=n, vchValor=v, vchDescripcion=desc))
    for doc, c, n, color, o in d.ESTATUS:
        db.add(m.GENEstatus(vchDocumento=doc, vchClave=c, vchNombre=n, vchColor=color, intOrden=o))
    for doc, n, pref in d.FOLIOS:
        db.add(m.GENFolio(vchDocumento=doc, vchNombre=n, vchPrefijo=pref, intConsecutivo=0, intLongitud=6))

    # ------------------------------------------------------------ COM / INV catálogos
    for c, n in d.TIPOS_COMPRA:
        db.add(m.COMTipoCompra(vchClave=c, vchNombre=n))
    for c, n, o in d.PRIORIDADES:
        db.add(m.COMPrioridad(vchClave=c, vchNombre=n, intOrden=o))
    for c, n, nat in d.TIPOS_MOVIMIENTO:
        db.add(m.INVTipoMovimiento(vchClave=c, vchNombre=n, intNaturaleza=nat))

    # ------------------------------------------------------------ presupuesto
    cuentas = {}
    for cta, nombre, padre, afectable in d.CUENTAS:
        nivel = 1 if padre is None else db.get(m.PTOCuentaContable, cuentas[padre]).intNivel + 1
        cuentas[cta] = add(m.PTOCuentaContable(vchCuenta=cta, vchNombre=nombre, intPTOCuentaContablePadreLink=cuentas.get(padre),
                                               intNivel=nivel, bitAfectable=afectable)).intPTOCuentaContableKey
    centros = {c: add(m.PTOCentroCosto(vchClave=c, vchNombre=n, intSEGUsuarioResponsableLink=usuarios[r], intGENDepartamentoLink=deptos[dep],
                                       intGENUbicacionLink=ubicaciones[ubi])).intPTOCentroCostoKey for c, n, r, dep, ubi in d.CENTROS}
    for usr, (ccs, ctas) in d.ASIGNACIONES.items():
        for cc in ccs:
            db.add(m.PTOUsuarioCentroCosto(intSEGUsuarioLink=usuarios[usr], intPTOCentroCostoLink=centros[cc]))
        for cta in ctas:
            db.add(m.PTOUsuarioCuentaContable(intSEGUsuarioLink=usuarios[usr], intPTOCuentaContableLink=cuentas[cta]))
    for anio in (2026, 2027):
        for cc, cta, anual in d.PRESUPUESTO:
            mensual = (Decimal(anual) / 12).quantize(Decimal("0.01"))
            p = add(m.PTOMastPresupuesto(intAnio=anio, intPTOCentroCostoLink=centros[cc], intPTOCuentaContableLink=cuentas[cta],
                                         decMontoAnual=mensual * 12))
            for mes in range(1, 13):
                db.add(m.PTODetPresupuesto(intPTOMastPresupuestoLink=p.intPTOMastPresupuestoKey, intMes=mes, decMonto=mensual))

    familias = {c: add(m.INVFamiliaMaterial(vchClave=c, vchNombre=n)).intINVFamiliaMaterialKey for c, n in d.FAMILIAS}
    for c, n, fam, um, cta, minimo in d.MATERIALES:
        db.add(m.INVMaterial(vchClave=c, vchNombre=n, intINVFamiliaMaterialLink=familias[fam], intGENUnidadMedidaLink=unidades[um],
                             intPTOCuentaContableLink=cuentas[cta], decStockMinimo=minimo, decStockMaximo=minimo * 5))
    for c, n, um, cta in d.SERVICIOS:
        db.add(m.COMServicio(vchClave=c, vchNombre=n, intGENUnidadMedidaLink=unidades[um], intPTOCuentaContableLink=cuentas[cta]))
    for c, n, ubi, resp in d.ALMACENES:
        db.add(m.INVAlmacen(vchClave=c, vchNombre=n, intGENUbicacionLink=ubicaciones[ubi], intSEGUsuarioResponsableLink=usuarios[resp]))

    monedas = {"MXN": mxn.intGENMonedaKey, "USD": usd.intGENMonedaKey}
    for c, rs, nc, rfc, tipo, pais, edo, ciudad, mon, cond, forma, correo in d.PROVEEDORES:
        p = add(m.COMMastProveedor(vchClave=c, vchRazonSocial=rs, vchNombreComercial=nc, vchRFC=rfc, intGENTipoProveedorLink=tipos_prov[tipo],
                                   intGENPaisLink=paises[pais], intGENEstadoLink=estados.get(edo), vchCiudad=ciudad, intGENMonedaLink=monedas[mon],
                                   intGENCondicionPagoLink=condiciones[cond], intGENFormaPagoLink=formas[forma], vchCorreo=correo))
        db.add(m.COMDetProveedorContacto(intCOMMastProveedorLink=p.intCOMMastProveedorKey, vchNombre="Ejecutivo de ventas",
                                         vchCorreo=correo, bitPrincipal=True))
        if pais == "MEX":
            db.add(m.COMDetProveedorCuenta(intCOMMastProveedorLink=p.intCOMMastProveedorKey, intGENBancoLink=bancos["BBVA"],
                                           intGENMonedaLink=monedas[mon], vchCuenta="0123456789", bitPrincipal=True))

    for c, n, orden, minimo, maximo, por_cc, usrs in d.NIVELES_AUTORIZACION:
        nv = add(m.COMNivelAutorizacion(vchClave=c, vchNombre=n, intOrden=orden, decMontoMinimo=Decimal(str(minimo)),
                                        decMontoMaximo=Decimal(str(maximo)) if maximo else None, bitResponsableCentroCosto=por_cc))
        for usr in usrs:
            db.add(m.COMNivelAutorizacionUsuario(intCOMNivelAutorizacionLink=nv.intCOMNivelAutorizacionKey, intSEGUsuarioLink=usuarios[usr]))

    db.commit()
    return True
