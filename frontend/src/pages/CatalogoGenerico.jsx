import { useCallback, useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { CloudDownload, Pencil, Plus, RotateCcw, Trash2 } from 'lucide-react'
import { api } from '../api'
import { useAuth } from '../auth'
import Tabla from '../components/Tabla'
import { Boton, Campo, Cargando, Encabezado, Entrada, Modal, Selector, limpiarOpciones, useAvisos } from '../components/ui'
import { cantidad, fecha, hoy } from '../format'

function ControlCampo({ campo, valor, onChange, deshabilitado }) {
  if (campo.tipo === 'select') return <Selector catalogo={campo.ref} value={valor} onChange={onChange} disabled={deshabilitado} />
  if (campo.tipo === 'bool') {
    return (
      <label className="flex h-[34px] items-center gap-2 text-sm">
        <input type="checkbox" className="h-4 w-4 accent-palma-700" checked={!!valor} disabled={deshabilitado} onChange={(e) => onChange(e.target.checked)} />
        {valor ? 'Sí' : 'No'}
      </label>
    )
  }
  const tipo = { entero: 'number', decimal: 'number', fecha: 'date' }[campo.tipo] || 'text'
  return <Entrada type={tipo} step={campo.tipo === 'decimal' ? 'any' : undefined} maxLength={campo.max || undefined}
    value={tipo === 'date' && valor ? String(valor).slice(0, 10) : valor} disabled={deshabilitado} onChange={(e) => onChange(e.target.value)} />
}

function Banxico({ onListo }) {
  const [abierto, setAbierto] = useState(false)
  const [rango, setRango] = useState({ desde: hoy().slice(0, 8) + '01', hasta: hoy() })
  const avisar = useAvisos()
  const importar = async () => {
    try {
      const r = await api('/api/tipo-cambio/banxico', { method: 'POST', body: rango })
      avisar(`Tipos de cambio importados: ${r.nuevos} nuevos, ${r.actualizados} actualizados`)
      setAbierto(false)
      onListo()
    } catch (e) { avisar(e.message, 'error') }
  }
  return (
    <>
      <Boton variante="secundario" icono={CloudDownload} onClick={() => setAbierto(true)}>Importar de Banxico</Boton>
      <Modal abierto={abierto} titulo="Importar tipo de cambio FIX (Banxico)" onCerrar={() => setAbierto(false)} ancho="max-w-md"
        pie={<><Boton variante="secundario" onClick={() => setAbierto(false)}>Cancelar</Boton><Boton onClick={importar}>Importar</Boton></>}>
        <div className="grid grid-cols-2 gap-3">
          <Campo etiqueta="Desde"><Entrada type="date" value={rango.desde} onChange={(e) => setRango({ ...rango, desde: e.target.value })} /></Campo>
          <Campo etiqueta="Hasta"><Entrada type="date" value={rango.hasta} onChange={(e) => setRango({ ...rango, hasta: e.target.value })} /></Campo>
        </div>
        <p className="mt-3 text-xs text-stone-500">Requiere configurar BANXICO_TOKEN en el servidor. Serie SF43718 (FIX).</p>
      </Modal>
    </>
  )
}

export default function CatalogoGenerico() {
  const { clave } = useParams()
  const { puede } = useAuth()
  const avisar = useAvisos()
  const [meta, setMeta] = useState(null)
  const [filas, setFilas] = useState([])
  const [cargando, setCargando] = useState(true)
  const [inactivos, setInactivos] = useState(false)
  const [edicion, setEdicion] = useState(null) // {registro, nuevo}
  const [guardando, setGuardando] = useState(false)

  const cargar = useCallback(async () => {
    setCargando(true)
    try { setFilas(await api(`/api/catalogos/${clave}?inactivos=${inactivos}`)) } catch (e) { avisar(e.message, 'error') } finally { setCargando(false) }
  }, [clave, inactivos, avisar])

  useEffect(() => { setMeta(null); api(`/api/catalogos/${clave}/meta`).then(setMeta).catch((e) => avisar(e.message, 'error')) }, [clave, avisar])
  useEffect(() => { cargar() }, [cargar])

  if (!meta) return <Cargando />
  const p = (x) => puede(clave, x)

  const columnas = meta.campos.filter((c) => c.lista).map((c) => ({
    clave: c.nombre,
    titulo: c.etiqueta,
    num: c.tipo === 'decimal' || c.tipo === 'entero',
    valor: (f) => c.tipo === 'select' ? f[c.nombre + '__label'] : c.tipo === 'fecha' ? fecha(f[c.nombre])
      : c.tipo === 'decimal' ? cantidad(f[c.nombre]) : f[c.nombre],
  }))
  if (inactivos) columnas.push({ clave: 'bitActivo', titulo: 'Activo', valor: (f) => f.bitActivo })
  columnas.push({
    clave: '_acciones', titulo: '', sinExportar: true, className: 'w-px',
    render: (f) => (
      <div className="flex justify-end gap-1" onClick={(e) => e.stopPropagation()}>
        {p('MODIFICAR') && <Boton variante="fantasma" icono={Pencil} title="Modificar" onClick={() => setEdicion({ registro: { ...f }, nuevo: false })} />}
        {p('BAJA') && !meta.sistema && (f.bitActivo
          ? <Boton variante="fantasma" icono={Trash2} title="Dar de baja" onClick={() => baja(f)} />
          : <Boton variante="fantasma" icono={RotateCcw} title="Reactivar" onClick={() => reactivar(f)} />)}
      </div>
    ),
  })

  const baja = async (f) => {
    if (!window.confirm('¿Dar de baja el registro?')) return
    try { await api(`/api/catalogos/${clave}/${f[meta.pk]}`, { method: 'DELETE' }); limpiarOpciones(clave); avisar('Registro dado de baja'); cargar() } catch (e) { avisar(e.message, 'error') }
  }
  const reactivar = async (f) => {
    try { await api(`/api/catalogos/${clave}/${f[meta.pk]}/reactivar`, { method: 'POST' }); limpiarOpciones(clave); avisar('Registro reactivado'); cargar() } catch (e) { avisar(e.message, 'error') }
  }
  const guardar = async () => {
    setGuardando(true)
    try {
      const { registro, nuevo } = edicion
      const cuerpo = Object.fromEntries(meta.campos.map((c) => [c.nombre, registro[c.nombre] ?? null]))
      await api(`/api/catalogos/${clave}${nuevo ? '' : '/' + registro[meta.pk]}`, { method: nuevo ? 'POST' : 'PUT', body: cuerpo })
      limpiarOpciones(clave)
      avisar(nuevo ? 'Registro creado' : 'Registro actualizado')
      setEdicion(null)
      cargar()
    } catch (e) { avisar(e.message, 'error') } finally { setGuardando(false) }
  }

  return (
    <div>
      <Encabezado titulo={meta.titulo} subtitulo={meta.sistema ? 'Catálogo de sistema: las claves no se pueden modificar ni dar de baja' : 'Catálogo'}>
        {clave === 'GEN_TIPO_CAMBIO' && p('ALTA') && <Banxico onListo={cargar} />}
        {p('ALTA') && <Boton icono={Plus} onClick={() => setEdicion({ registro: { bitActivo: true }, nuevo: true })}>Nuevo</Boton>}
      </Encabezado>
      <Tabla columnas={columnas} filas={filas} cargando={cargando} exportar={p('EXPORTAR')} nombre={meta.titulo}
        onFila={p('MODIFICAR') ? (f) => setEdicion({ registro: { ...f }, nuevo: false }) : undefined}
        herramientas={<label className="flex items-center gap-1.5 text-sm text-stone-600"><input type="checkbox" className="accent-palma-700" checked={inactivos} onChange={(e) => setInactivos(e.target.checked)} />Mostrar inactivos</label>} />
      <Modal abierto={!!edicion} titulo={edicion?.nuevo ? `Nuevo · ${meta.titulo}` : `Modificar · ${meta.titulo}`} onCerrar={() => setEdicion(null)}
        pie={<><Boton variante="secundario" onClick={() => setEdicion(null)}>Cancelar</Boton><Boton cargando={guardando} onClick={guardar}>Guardar</Boton></>}>
        {edicion && (
          <div className="grid gap-3 sm:grid-cols-2">
            {meta.campos.map((c) => (
              <Campo key={c.nombre} etiqueta={c.etiqueta} requerido={c.requerido} className={c.max > 150 ? 'sm:col-span-2' : ''}>
                <ControlCampo campo={c} valor={edicion.registro[c.nombre]} deshabilitado={!edicion.nuevo && c.soloLecturaEdicion}
                  onChange={(v) => setEdicion((e) => ({ ...e, registro: { ...e.registro, [c.nombre]: v } }))} />
              </Campo>
            ))}
          </div>
        )}
      </Modal>
    </div>
  )
}
