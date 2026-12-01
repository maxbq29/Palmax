import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { AlertTriangle, CheckCircle2, Loader2, X } from 'lucide-react'
import { api } from '../api'

export function cx(...c) { return c.filter(Boolean).join(' ') }

const VARIANTES = {
  primario: 'bg-palma-700 text-white hover:bg-palma-800 shadow-sm',
  secundario: 'bg-white text-stone-700 border border-stone-300 hover:bg-stone-50 shadow-sm',
  peligro: 'bg-red-600 text-white hover:bg-red-700 shadow-sm',
  exito: 'bg-emerald-600 text-white hover:bg-emerald-700 shadow-sm',
  fantasma: 'text-stone-600 hover:bg-stone-100',
}

export function Boton({ variante = 'primario', icono: Icono, cargando, className, children, ...props }) {
  return (
    <button
      type="button"
      {...props}
      disabled={props.disabled || cargando}
      className={cx('inline-flex items-center justify-center gap-1.5 rounded-md px-3 py-1.5 text-sm font-medium transition disabled:cursor-not-allowed disabled:opacity-50',
        VARIANTES[variante], className)}
    >
      {cargando ? <Loader2 className="h-4 w-4 animate-spin" /> : Icono && <Icono className="h-4 w-4" />}
      {children}
    </button>
  )
}

export function Campo({ etiqueta, requerido, children, className, ayuda }) {
  return (
    <label className={cx('block', className)}>
      <span className="mb-1 block text-xs font-medium text-stone-600">
        {etiqueta}{requerido && <span className="text-red-500"> *</span>}
      </span>
      {children}
      {ayuda && <span className="mt-0.5 block text-xs text-stone-400">{ayuda}</span>}
    </label>
  )
}

export function Entrada(props) { return <input {...props} className={cx('input', props.className)} value={props.value ?? ''} /> }
export function AreaTexto(props) { return <textarea rows={3} {...props} className={cx('input', props.className)} value={props.value ?? ''} /> }

const cacheOpciones = {}
export function limpiarOpciones(clave) { Object.keys(cacheOpciones).forEach((k) => k.startsWith(clave) && delete cacheOpciones[k]) }

export function useOpciones(clave, filtros = {}) {
  const llave = clave ? clave + JSON.stringify(filtros) : null
  const [ops, setOps] = useState(llave && cacheOpciones[llave] ? cacheOpciones[llave] : [])
  useEffect(() => {
    if (!llave) return
    if (cacheOpciones[llave]) { setOps(cacheOpciones[llave]); return }
    let vivo = true
    const params = new URLSearchParams(Object.entries(filtros).filter(([, v]) => v !== '' && v != null)).toString()
    api(`/api/catalogos/${clave}/opciones${params ? '?' + params : ''}`)
      .then((r) => { cacheOpciones[llave] = r; if (vivo) setOps(r) })
      .catch(() => vivo && setOps([]))
    return () => { vivo = false }
  }, [llave]) // eslint-disable-line react-hooks/exhaustive-deps
  return ops
}

export function Selector({ catalogo, opciones, filtros, value, onChange, vacio = 'Seleccione...', className, ...props }) {
  const remotas = useOpciones(opciones ? null : catalogo, filtros)
  const lista = opciones || remotas
  return (
    <select {...props} className={cx('input', className)} value={value ?? ''}
      onChange={(e) => onChange(e.target.value === '' ? null : (isNaN(e.target.value) ? e.target.value : Number(e.target.value)))}>
      <option value="">{vacio}</option>
      {lista.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
    </select>
  )
}

const COLORES = {
  amber: 'bg-amber-100 text-amber-800 ring-amber-600/20', blue: 'bg-sky-100 text-sky-800 ring-sky-600/20',
  indigo: 'bg-indigo-100 text-indigo-800 ring-indigo-600/20', green: 'bg-emerald-100 text-emerald-800 ring-emerald-600/20',
  gray: 'bg-stone-100 text-stone-600 ring-stone-500/20', red: 'bg-red-100 text-red-800 ring-red-600/20',
}
export function Estatus({ estatus }) {
  if (!estatus) return null
  return <span className={cx('inline-flex rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset', COLORES[estatus.color] || COLORES.gray)}>{estatus.nombre}</span>
}

export function Tarjeta({ titulo, acciones, children, className }) {
  return (
    <section className={cx('rounded-lg border border-stone-200 bg-white shadow-sm', className)}>
      {(titulo || acciones) && (
        <header className="flex flex-wrap items-center justify-between gap-2 border-b border-stone-100 px-4 py-2.5">
          <h2 className="text-sm font-semibold text-stone-700">{titulo}</h2>
          <div className="flex flex-wrap gap-2">{acciones}</div>
        </header>
      )}
      <div className="p-4">{children}</div>
    </section>
  )
}

export function Encabezado({ titulo, subtitulo, children }) {
  return (
    <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
      <div>
        <h1 className="text-xl font-semibold text-stone-800">{titulo}</h1>
        {subtitulo && <p className="text-sm text-stone-500">{subtitulo}</p>}
      </div>
      <div className="no-print flex flex-wrap gap-2">{children}</div>
    </div>
  )
}

export function Modal({ abierto, titulo, onCerrar, children, pie, ancho = 'max-w-2xl' }) {
  useEffect(() => {
    if (!abierto) return
    const esc = (e) => e.key === 'Escape' && onCerrar?.()
    window.addEventListener('keydown', esc)
    return () => window.removeEventListener('keydown', esc)
  }, [abierto, onCerrar])
  if (!abierto) return null
  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-black/40 p-4 sm:p-8">
      <div className={cx('w-full rounded-lg bg-white shadow-xl', ancho)}>
        <div className="flex items-center justify-between border-b border-stone-200 px-4 py-3">
          <h3 className="font-semibold text-stone-800">{titulo}</h3>
          {onCerrar && <button onClick={onCerrar} className="rounded p-1 text-stone-400 hover:bg-stone-100" aria-label="Cerrar"><X className="h-5 w-5" /></button>}
        </div>
        <div className="max-h-[70vh] overflow-y-auto p-4">{children}</div>
        {pie && <div className="flex justify-end gap-2 border-t border-stone-200 bg-stone-50 px-4 py-3">{pie}</div>}
      </div>
    </div>
  )
}

export function Cargando() {
  return <div className="flex items-center justify-center p-10 text-stone-400"><Loader2 className="h-6 w-6 animate-spin" /></div>
}

export function Vacio({ texto = 'Sin registros' }) {
  return <div className="p-8 text-center text-sm text-stone-400">{texto}</div>
}

export function Dato({ etiqueta, children }) {
  return (
    <div>
      <dt className="text-xs text-stone-500">{etiqueta}</dt>
      <dd className="text-sm font-medium text-stone-800">{children || <span className="text-stone-300">—</span>}</dd>
    </div>
  )
}

// ----------------------------------------------------------------- avisos
const AvisoContext = createContext(null)
export function AvisosProvider({ children }) {
  const [avisos, setAvisos] = useState([])
  const avisar = useCallback((texto, tipo = 'ok') => {
    const id = Math.random()
    setAvisos((a) => [...a, { id, texto, tipo }])
    setTimeout(() => setAvisos((a) => a.filter((x) => x.id !== id)), tipo === 'error' ? 7000 : 4000)
  }, [])
  return (
    <AvisoContext.Provider value={avisar}>
      {children}
      <div className="fixed bottom-4 right-4 z-[60] flex w-80 max-w-[calc(100vw-2rem)] flex-col gap-2">
        {avisos.map((a) => (
          <div key={a.id} className={cx('flex items-start gap-2 rounded-md px-3 py-2 text-sm shadow-lg',
            a.tipo === 'error' ? 'bg-red-600 text-white' : a.tipo === 'aviso' ? 'bg-amber-500 text-white' : 'bg-palma-800 text-white')}>
            {a.tipo === 'ok' ? <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0" /> : <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />}
            <span>{a.texto}</span>
          </div>
        ))}
      </div>
    </AvisoContext.Provider>
  )
}
export const useAvisos = () => useContext(AvisoContext)

/** Diálogo para pedir un motivo/comentario (rechazos, cancelaciones, autorizaciones). */
export function DialogoMotivo({ abierto, titulo, etiqueta = 'Motivo', requerido = true, variante = 'primario', textoBoton = 'Aceptar', onCerrar, onAceptar }) {
  const [texto, setTexto] = useState('')
  const [enviando, setEnviando] = useState(false)
  useEffect(() => { if (abierto) setTexto('') }, [abierto])
  const aceptar = async () => {
    setEnviando(true)
    try { await onAceptar(texto) } finally { setEnviando(false) }
  }
  return (
    <Modal abierto={abierto} titulo={titulo} onCerrar={onCerrar} ancho="max-w-md"
      pie={<><Boton variante="secundario" onClick={onCerrar}>Cerrar</Boton>
        <Boton variante={variante} cargando={enviando} disabled={requerido && !texto.trim()} onClick={aceptar}>{textoBoton}</Boton></>}>
      <Campo etiqueta={etiqueta} requerido={requerido}><AreaTexto autoFocus value={texto} onChange={(e) => setTexto(e.target.value)} /></Campo>
    </Modal>
  )
}
