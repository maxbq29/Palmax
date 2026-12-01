import { useCallback, useEffect, useState } from 'react'
import { Plus, RotateCcw, Trash2 } from 'lucide-react'
import { api } from '../../api'
import { useAuth } from '../../auth'
import Tabla from '../../components/Tabla'
import { Boton, Campo, Encabezado, Entrada, Modal, Selector, useAvisos, useOpciones } from '../../components/ui'
import { fechaHora } from '../../format'

function ListaChecks({ opciones, seleccion, onChange }) {
  const toggle = (v) => onChange(seleccion.includes(v) ? seleccion.filter((x) => x !== v) : [...seleccion, v])
  return (
    <div className="max-h-48 space-y-1 overflow-y-auto rounded-md border border-stone-200 p-2">
      {opciones.map((o) => (
        <label key={o.value} className="flex items-center gap-2 text-sm">
          <input type="checkbox" className="accent-palma-700" checked={seleccion.includes(o.value)} onChange={() => toggle(o.value)} />{o.label}
        </label>
      ))}
    </div>
  )
}

const VACIO = { vchUsuario: '', vchNombre: '', vchCorreo: '', intGENDepartamentoLink: null, intSEGPerfilLink: null, contrasena: '', bitCambiarContrasena: true, centros: [], cuentas: [] }

export default function Usuarios() {
  const { puede, sesion } = useAuth()
  const avisar = useAvisos()
  const [filas, setFilas] = useState([])
  const [cargando, setCargando] = useState(true)
  const [inactivos, setInactivos] = useState(false)
  const [edicion, setEdicion] = useState(null)
  const centros = useOpciones('PTO_CENTRO_COSTO')
  const cuentas = useOpciones('PTO_CUENTA_CONTABLE')

  const cargar = useCallback(async () => {
    setCargando(true)
    try { setFilas(await api(`/api/seguridad/usuarios?inactivos=${inactivos}`)) } catch (e) { avisar(e.message, 'error') } finally { setCargando(false) }
  }, [inactivos, avisar])
  useEffect(() => { cargar() }, [cargar])

  const abrir = async (f) => {
    if (!f) return setEdicion({ ...VACIO, nuevo: true })
    if (!puede('SEG_USUARIO', 'MODIFICAR')) return
    const d = await api(`/api/seguridad/usuarios/${f.intSEGUsuarioKey}`)
    setEdicion({ ...VACIO, ...d, contrasena: '', nuevo: false })
  }
  const guardar = async () => {
    try {
      const { nuevo, intSEGUsuarioKey, ...cuerpo } = edicion
      await api(`/api/seguridad/usuarios${nuevo ? '' : '/' + intSEGUsuarioKey}`, { method: nuevo ? 'POST' : 'PUT', body: cuerpo })
      avisar('Usuario guardado'); setEdicion(null); cargar()
    } catch (e) { avisar(e.message, 'error') }
  }
  const cambiarActivo = async (f) => {
    try {
      if (f.bitActivo) await api(`/api/seguridad/usuarios/${f.intSEGUsuarioKey}`, { method: 'DELETE' })
      else await api(`/api/seguridad/usuarios/${f.intSEGUsuarioKey}/reactivar`, { method: 'POST' })
      cargar()
    } catch (e) { avisar(e.message, 'error') }
  }
  const set = (k) => (v) => setEdicion((e) => ({ ...e, [k]: v?.target ? v.target.value : v }))

  return (
    <div>
      <Encabezado titulo="Usuarios" subtitulo="Usuarios del sistema, su perfil y los centros de costos y cuentas que pueden usar">
        {puede('SEG_USUARIO', 'ALTA') && <Boton icono={Plus} onClick={() => abrir(null)}>Nuevo usuario</Boton>}
      </Encabezado>
      <Tabla filas={filas} cargando={cargando} onFila={abrir} exportar={puede('SEG_USUARIO', 'EXPORTAR')} nombre="Usuarios"
        herramientas={<label className="flex items-center gap-1.5 text-sm text-stone-600"><input type="checkbox" className="accent-palma-700" checked={inactivos} onChange={(e) => setInactivos(e.target.checked)} />Mostrar inactivos</label>}
        columnas={[
          { clave: 'vchUsuario', titulo: 'Usuario' }, { clave: 'vchNombre', titulo: 'Nombre' }, { clave: 'vchCorreo', titulo: 'Correo' },
          { clave: 'intSEGPerfilLink__label', titulo: 'Perfil' }, { clave: 'intGENDepartamentoLink__label', titulo: 'Departamento' },
          { clave: 'dtmUltimoAcceso', titulo: 'Último acceso', valor: (f) => fechaHora(f.dtmUltimoAcceso) },
          { clave: '_a', titulo: '', sinExportar: true, render: (f) => puede('SEG_USUARIO', 'BAJA') && f.intSEGUsuarioKey !== sesion.id && (
            <span onClick={(e) => e.stopPropagation()}><Boton variante="fantasma" icono={f.bitActivo ? Trash2 : RotateCcw} title={f.bitActivo ? 'Dar de baja' : 'Reactivar'} onClick={() => cambiarActivo(f)} /></span>) },
        ]} />
      <Modal abierto={!!edicion} titulo={edicion?.nuevo ? 'Nuevo usuario' : 'Modificar usuario'} onCerrar={() => setEdicion(null)} ancho="max-w-3xl"
        pie={<><Boton variante="secundario" onClick={() => setEdicion(null)}>Cancelar</Boton><Boton onClick={guardar}>Guardar</Boton></>}>
        {edicion && (
          <div className="grid gap-3 sm:grid-cols-2">
            <Campo etiqueta="Usuario" requerido><Entrada value={edicion.vchUsuario} onChange={set('vchUsuario')} /></Campo>
            <Campo etiqueta="Nombre completo" requerido><Entrada value={edicion.vchNombre} onChange={set('vchNombre')} /></Campo>
            <Campo etiqueta="Correo"><Entrada type="email" value={edicion.vchCorreo} onChange={set('vchCorreo')} /></Campo>
            <Campo etiqueta="Departamento"><Selector catalogo="GEN_DEPARTAMENTO" value={edicion.intGENDepartamentoLink} onChange={set('intGENDepartamentoLink')} /></Campo>
            <Campo etiqueta="Perfil" requerido><Selector catalogo="SEG_PERFIL" value={edicion.intSEGPerfilLink} onChange={set('intSEGPerfilLink')} /></Campo>
            <Campo etiqueta={edicion.nuevo ? 'Contraseña inicial' : 'Nueva contraseña (opcional)'} requerido={edicion.nuevo} ayuda="Mínimo 8 caracteres">
              <Entrada type="password" value={edicion.contrasena} onChange={set('contrasena')} autoComplete="new-password" />
            </Campo>
            <label className="flex items-center gap-2 text-sm sm:col-span-2">
              <input type="checkbox" className="accent-palma-700" checked={edicion.bitCambiarContrasena} onChange={(e) => set('bitCambiarContrasena')(e.target.checked)} />
              Solicitar cambio de contraseña en el siguiente inicio de sesión
            </label>
            <Campo etiqueta="Centros de costos asignados"><ListaChecks opciones={centros} seleccion={edicion.centros} onChange={set('centros')} /></Campo>
            <Campo etiqueta="Cuentas contables asignadas"><ListaChecks opciones={cuentas} seleccion={edicion.cuentas} onChange={set('cuentas')} /></Campo>
          </div>
        )}
      </Modal>
    </div>
  )
}
