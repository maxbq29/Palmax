import { useCallback, useEffect, useState } from 'react'
import { Plus, RotateCcw, Trash2, X } from 'lucide-react'
import { api } from '../../api'
import { useAuth } from '../../auth'
import Tabla from '../../components/Tabla'
import { AreaTexto, Boton, Campo, Encabezado, Entrada, Modal, Selector, cx, limpiarOpciones, useAvisos } from '../../components/ui'

const V = 'COM_PROVEEDOR'
const VACIO = {
  vchClave: '', vchRazonSocial: '', vchNombreComercial: '', vchRFC: '', intGENTipoProveedorLink: null, intGENPaisLink: null,
  intGENEstadoLink: null, vchCiudad: '', vchDireccion: '', vchCodigoPostal: '', vchTelefono: '', vchCorreo: '',
  intGENMonedaLink: null, intGENCondicionPagoLink: null, intGENFormaPagoLink: null, vchObservaciones: '', contactos: [], cuentas: [],
}

export default function Proveedores() {
  const { puede } = useAuth()
  const avisar = useAvisos()
  const [filas, setFilas] = useState([])
  const [cargando, setCargando] = useState(true)
  const [inactivos, setInactivos] = useState(false)
  const [p, setP] = useState(null)
  const [pestana, setPestana] = useState('general')

  const cargar = useCallback(async () => {
    setCargando(true)
    try { setFilas(await api(`/api/proveedores?inactivos=${inactivos}`)) } catch (e) { avisar(e.message, 'error') } finally { setCargando(false) }
  }, [inactivos, avisar])
  useEffect(() => { cargar() }, [cargar])

  const abrir = async (f) => {
    setPestana('general')
    if (!f) return setP({ ...VACIO, nuevo: true })
    setP({ ...(await api(`/api/proveedores/${f.intCOMMastProveedorKey}`)), nuevo: false })
  }
  const soloLectura = p && !p.nuevo && !puede(V, 'MODIFICAR')
  const set = (k) => (v) => setP((x) => ({ ...x, [k]: v?.target ? v.target.value : v }))
  const setDet = (lista, i, k, v) => setP((x) => ({ ...x, [lista]: x[lista].map((r, j) => (j === i ? { ...r, [k]: v } : r)) }))
  const guardar = async () => {
    try {
      const { nuevo, intCOMMastProveedorKey, ...cuerpo } = p
      await api(`/api/proveedores${nuevo ? '' : '/' + intCOMMastProveedorKey}`, { method: nuevo ? 'POST' : 'PUT', body: cuerpo })
      limpiarOpciones('COM_PROVEEDOR'); avisar('Proveedor guardado'); setP(null); cargar()
    } catch (e) { avisar(e.message, 'error') }
  }
  const cambiarActivo = async (f) => {
    try {
      await api(`/api/proveedores/${f.intCOMMastProveedorKey}${f.bitActivo ? '' : '/reactivar'}`, { method: f.bitActivo ? 'DELETE' : 'POST' })
      limpiarOpciones('COM_PROVEEDOR'); cargar()
    } catch (e) { avisar(e.message, 'error') }
  }

  const pestanas = [['general', 'Datos generales'], ['contactos', `Contactos (${p?.contactos.length || 0})`], ['cuentas', `Cuentas bancarias (${p?.cuentas.length || 0})`]]

  return (
    <div>
      <Encabezado titulo="Proveedores" subtitulo="Catálogo de proveedores de materiales y servicios">
        {puede(V, 'ALTA') && <Boton icono={Plus} onClick={() => abrir(null)}>Nuevo proveedor</Boton>}
      </Encabezado>
      <Tabla filas={filas} cargando={cargando} onFila={abrir} exportar={puede(V, 'EXPORTAR')} nombre="Proveedores"
        herramientas={<label className="flex items-center gap-1.5 text-sm text-stone-600"><input type="checkbox" className="accent-palma-700" checked={inactivos} onChange={(e) => setInactivos(e.target.checked)} />Mostrar inactivos</label>}
        columnas={[
          { clave: 'vchClave', titulo: 'Clave' }, { clave: 'vchRazonSocial', titulo: 'Razón social' }, { clave: 'vchRFC', titulo: 'RFC' },
          { clave: 'intGENTipoProveedorLink__label', titulo: 'Tipo' }, { clave: 'intGENPaisLink__label', titulo: 'País' },
          { clave: 'intGENMonedaLink__label', titulo: 'Moneda' }, { clave: 'intGENCondicionPagoLink__label', titulo: 'Condición de pago' },
          { clave: 'vchCorreo', titulo: 'Correo' },
          { clave: '_a', titulo: '', sinExportar: true, render: (f) => puede(V, 'BAJA') && (
            <span onClick={(e) => e.stopPropagation()}><Boton variante="fantasma" icono={f.bitActivo ? Trash2 : RotateCcw} title={f.bitActivo ? 'Dar de baja' : 'Reactivar'} onClick={() => cambiarActivo(f)} /></span>) },
        ]} />
      <Modal abierto={!!p} titulo={p?.nuevo ? 'Nuevo proveedor' : p?.vchRazonSocial} onCerrar={() => setP(null)} ancho="max-w-4xl"
        pie={<><Boton variante="secundario" onClick={() => setP(null)}>Cerrar</Boton>{!soloLectura && <Boton onClick={guardar}>Guardar</Boton>}</>}>
        {p && (
          <fieldset disabled={soloLectura}>
            <div className="mb-4 flex gap-1 border-b border-stone-200">
              {pestanas.map(([k, l]) => (
                <button key={k} type="button" onClick={() => setPestana(k)}
                  className={cx('-mb-px border-b-2 px-3 py-2 text-sm', pestana === k ? 'border-palma-600 font-medium text-palma-700' : 'border-transparent text-stone-500')}>{l}</button>
              ))}
            </div>
            {pestana === 'general' && (
              <div className="grid gap-3 sm:grid-cols-3">
                <Campo etiqueta="Clave" requerido><Entrada value={p.vchClave} onChange={set('vchClave')} /></Campo>
                <Campo etiqueta="Razón social" requerido className="sm:col-span-2"><Entrada value={p.vchRazonSocial} onChange={set('vchRazonSocial')} /></Campo>
                <Campo etiqueta="RFC / Tax ID" requerido><Entrada value={p.vchRFC} onChange={set('vchRFC')} /></Campo>
                <Campo etiqueta="Nombre comercial" className="sm:col-span-2"><Entrada value={p.vchNombreComercial} onChange={set('vchNombreComercial')} /></Campo>
                <Campo etiqueta="Tipo de proveedor" requerido><Selector catalogo="GEN_TIPO_PROVEEDOR" value={p.intGENTipoProveedorLink} onChange={set('intGENTipoProveedorLink')} /></Campo>
                <Campo etiqueta="País" requerido><Selector catalogo="GEN_PAIS" value={p.intGENPaisLink} onChange={(v) => setP((x) => ({ ...x, intGENPaisLink: v, intGENEstadoLink: null }))} /></Campo>
                <Campo etiqueta="Estado"><Selector catalogo="GEN_ESTADO" filtros={{ intGENPaisLink: p.intGENPaisLink || 0 }} value={p.intGENEstadoLink} onChange={set('intGENEstadoLink')} /></Campo>
                <Campo etiqueta="Ciudad"><Entrada value={p.vchCiudad} onChange={set('vchCiudad')} /></Campo>
                <Campo etiqueta="Código postal"><Entrada value={p.vchCodigoPostal} onChange={set('vchCodigoPostal')} /></Campo>
                <Campo etiqueta="Teléfono"><Entrada value={p.vchTelefono} onChange={set('vchTelefono')} /></Campo>
                <Campo etiqueta="Dirección" className="sm:col-span-2"><Entrada value={p.vchDireccion} onChange={set('vchDireccion')} /></Campo>
                <Campo etiqueta="Correo"><Entrada type="email" value={p.vchCorreo} onChange={set('vchCorreo')} /></Campo>
                <Campo etiqueta="Moneda" requerido><Selector catalogo="GEN_MONEDA" value={p.intGENMonedaLink} onChange={set('intGENMonedaLink')} /></Campo>
                <Campo etiqueta="Condición de pago" requerido><Selector catalogo="GEN_CONDICION_PAGO" value={p.intGENCondicionPagoLink} onChange={set('intGENCondicionPagoLink')} /></Campo>
                <Campo etiqueta="Forma de pago"><Selector catalogo="GEN_FORMA_PAGO" value={p.intGENFormaPagoLink} onChange={set('intGENFormaPagoLink')} /></Campo>
                <Campo etiqueta="Observaciones" className="sm:col-span-3"><AreaTexto value={p.vchObservaciones} onChange={set('vchObservaciones')} /></Campo>
              </div>
            )}
            {pestana === 'contactos' && (
              <div className="space-y-2">
                {p.contactos.map((c, i) => (
                  <div key={i} className="grid items-end gap-2 rounded-md border border-stone-200 p-2 sm:grid-cols-[1fr_1fr_1fr_1fr_auto_auto]">
                    <Campo etiqueta="Nombre" requerido><Entrada value={c.vchNombre} onChange={(e) => setDet('contactos', i, 'vchNombre', e.target.value)} /></Campo>
                    <Campo etiqueta="Puesto"><Entrada value={c.vchPuesto} onChange={(e) => setDet('contactos', i, 'vchPuesto', e.target.value)} /></Campo>
                    <Campo etiqueta="Teléfono"><Entrada value={c.vchTelefono} onChange={(e) => setDet('contactos', i, 'vchTelefono', e.target.value)} /></Campo>
                    <Campo etiqueta="Correo"><Entrada value={c.vchCorreo} onChange={(e) => setDet('contactos', i, 'vchCorreo', e.target.value)} /></Campo>
                    <label className="flex h-[34px] items-center gap-1 text-sm"><input type="checkbox" className="accent-palma-700" checked={!!c.bitPrincipal} onChange={(e) => setDet('contactos', i, 'bitPrincipal', e.target.checked)} />Principal</label>
                    <Boton variante="fantasma" icono={X} onClick={() => setP((x) => ({ ...x, contactos: x.contactos.filter((_, j) => j !== i) }))} />
                  </div>
                ))}
                <Boton variante="secundario" icono={Plus} onClick={() => setP((x) => ({ ...x, contactos: [...x.contactos, { vchNombre: '', bitPrincipal: false }] }))}>Agregar contacto</Boton>
              </div>
            )}
            {pestana === 'cuentas' && (
              <div className="space-y-2">
                {p.cuentas.map((c, i) => (
                  <div key={i} className="grid items-end gap-2 rounded-md border border-stone-200 p-2 sm:grid-cols-[1.2fr_0.8fr_1fr_1.2fr_0.8fr_auto_auto]">
                    <Campo etiqueta="Banco" requerido><Selector catalogo="GEN_BANCO" value={c.intGENBancoLink} onChange={(v) => setDet('cuentas', i, 'intGENBancoLink', v)} /></Campo>
                    <Campo etiqueta="Moneda" requerido><Selector catalogo="GEN_MONEDA" value={c.intGENMonedaLink} onChange={(v) => setDet('cuentas', i, 'intGENMonedaLink', v)} /></Campo>
                    <Campo etiqueta="Cuenta"><Entrada value={c.vchCuenta} onChange={(e) => setDet('cuentas', i, 'vchCuenta', e.target.value)} /></Campo>
                    <Campo etiqueta="CLABE"><Entrada maxLength={18} value={c.vchClabe} onChange={(e) => setDet('cuentas', i, 'vchClabe', e.target.value)} /></Campo>
                    <Campo etiqueta="SWIFT"><Entrada value={c.vchSwift} onChange={(e) => setDet('cuentas', i, 'vchSwift', e.target.value)} /></Campo>
                    <label className="flex h-[34px] items-center gap-1 text-sm"><input type="checkbox" className="accent-palma-700" checked={!!c.bitPrincipal} onChange={(e) => setDet('cuentas', i, 'bitPrincipal', e.target.checked)} />Principal</label>
                    <Boton variante="fantasma" icono={X} onClick={() => setP((x) => ({ ...x, cuentas: x.cuentas.filter((_, j) => j !== i) }))} />
                  </div>
                ))}
                <Boton variante="secundario" icono={Plus} onClick={() => setP((x) => ({ ...x, cuentas: [...x.cuentas, { bitPrincipal: false }] }))}>Agregar cuenta</Boton>
              </div>
            )}
          </fieldset>
        )}
      </Modal>
    </div>
  )
}
