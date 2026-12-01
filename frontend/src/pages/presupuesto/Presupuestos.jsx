import { useCallback, useEffect, useState } from 'react'
import { Plus, Trash2 } from 'lucide-react'
import { api } from '../../api'
import { useAuth } from '../../auth'
import Tabla from '../../components/Tabla'
import { AreaTexto, Boton, Campo, Encabezado, Entrada, Modal, Selector, useAvisos } from '../../components/ui'
import { dinero, redondear } from '../../format'

const V = 'PTO_PRESUPUESTO'
const MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']
const anioActual = new Date().getFullYear()
const ANIOS = [anioActual - 1, anioActual, anioActual + 1].map((a) => ({ value: a, label: String(a) }))

export default function Presupuestos() {
  const { puede } = useAuth()
  const avisar = useAvisos()
  const [anio, setAnio] = useState(anioActual)
  const [filas, setFilas] = useState([])
  const [cargando, setCargando] = useState(true)
  const [p, setP] = useState(null)
  const [anual, setAnual] = useState('')

  const cargar = useCallback(async () => {
    setCargando(true)
    try { setFilas(await api(`/api/presupuesto?anio=${anio}`)) } catch (e) { avisar(e.message, 'error') } finally { setCargando(false) }
  }, [anio, avisar])
  useEffect(() => { cargar() }, [cargar])

  const abrir = (f) => {
    setAnual('')
    if (!f) return setP({ nuevo: true, intAnio: anio, intPTOCentroCostoLink: null, intPTOCuentaContableLink: null, meses: Array(12).fill(''), vchComentario: '' })
    if (!puede(V, 'MODIFICAR')) return
    setP({ ...f, meses: f.meses.map(Number), nuevo: false })
  }
  const distribuir = () => {
    const total = Number(anual) || 0
    const mensual = redondear(total / 12)
    setP((x) => ({ ...x, meses: x.meses.map((_, i) => (i === 11 ? redondear(total - mensual * 11) : mensual)) }))
  }
  const guardar = async () => {
    try {
      const cuerpo = { intAnio: Number(p.intAnio), intPTOCentroCostoLink: p.intPTOCentroCostoLink, intPTOCuentaContableLink: p.intPTOCuentaContableLink,
        meses: p.meses.map((m) => Number(m) || 0), vchComentario: p.vchComentario }
      await api(`/api/presupuesto${p.nuevo ? '' : '/' + p.intPTOMastPresupuestoKey}`, { method: p.nuevo ? 'POST' : 'PUT', body: cuerpo })
      avisar('Presupuesto guardado'); setP(null); cargar()
    } catch (e) { avisar(e.message, 'error') }
  }
  const baja = async (f) => {
    if (!window.confirm('¿Dar de baja este presupuesto?')) return
    try { await api(`/api/presupuesto/${f.intPTOMastPresupuestoKey}`, { method: 'DELETE' }); cargar() } catch (e) { avisar(e.message, 'error') }
  }
  const total = filas.reduce((s, f) => s + Number(f.decMontoAnual), 0)

  return (
    <div>
      <Encabezado titulo="Presupuesto" subtitulo={`Presupuesto por centro de costos y cuenta contable (MXN) · Total ${anio}: $${dinero(total)}`}>
        <div className="w-28"><Selector opciones={ANIOS} value={anio} vacio="Año" onChange={(v) => v && setAnio(v)} /></div>
        {puede(V, 'ALTA') && <Boton icono={Plus} onClick={() => abrir(null)}>Nuevo</Boton>}
      </Encabezado>
      <Tabla filas={filas} cargando={cargando} onFila={abrir} exportar={puede(V, 'EXPORTAR')} nombre={`Presupuesto ${anio}`}
        columnas={[
          { clave: 'intPTOCentroCostoLink__label', titulo: 'Centro de costos' }, { clave: 'intPTOCuentaContableLink__label', titulo: 'Cuenta' },
          ...MESES.map((m, i) => ({ clave: `m${i}`, titulo: m, num: true, className: 'hidden xl:table-cell', valor: (f) => dinero(f.meses[i]) })),
          { clave: 'decMontoAnual', titulo: 'Anual', num: true, valor: (f) => dinero(f.decMontoAnual) },
          { clave: '_a', titulo: '', sinExportar: true, render: (f) => puede(V, 'BAJA') && <span onClick={(e) => e.stopPropagation()}><Boton variante="fantasma" icono={Trash2} onClick={() => baja(f)} /></span> },
        ]} />
      <Modal abierto={!!p} titulo={p?.nuevo ? 'Nuevo presupuesto' : 'Modificar presupuesto'} onCerrar={() => setP(null)} ancho="max-w-3xl"
        pie={<><Boton variante="secundario" onClick={() => setP(null)}>Cancelar</Boton><Boton onClick={guardar}>Guardar</Boton></>}>
        {p && (
          <div className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-3">
              <Campo etiqueta="Año" requerido><Entrada type="number" value={p.intAnio} onChange={(e) => setP({ ...p, intAnio: e.target.value })} /></Campo>
              <Campo etiqueta="Centro de costos" requerido><Selector catalogo="PTO_CENTRO_COSTO" value={p.intPTOCentroCostoLink} onChange={(v) => setP({ ...p, intPTOCentroCostoLink: v })} /></Campo>
              <Campo etiqueta="Cuenta contable" requerido><Selector catalogo="PTO_CUENTA_CONTABLE" value={p.intPTOCuentaContableLink} onChange={(v) => setP({ ...p, intPTOCuentaContableLink: v })} /></Campo>
            </div>
            <div className="flex items-end gap-2 rounded-md bg-stone-50 p-3">
              <Campo etiqueta="Monto anual a distribuir en 12 meses" className="flex-1"><Entrada type="number" step="any" value={anual} onChange={(e) => setAnual(e.target.value)} /></Campo>
              <Boton variante="secundario" onClick={distribuir}>Distribuir</Boton>
            </div>
            <div className="grid grid-cols-3 gap-3 sm:grid-cols-6">
              {MESES.map((m, i) => (
                <Campo key={m} etiqueta={m}><Entrada type="number" step="any" className="text-right" value={p.meses[i]}
                  onChange={(e) => setP({ ...p, meses: p.meses.map((x, j) => (j === i ? e.target.value : x)) })} /></Campo>
              ))}
            </div>
            <div className="text-right text-sm">Total anual: <b className="tabular-nums">${dinero(p.meses.reduce((s, x) => s + (Number(x) || 0), 0))}</b></div>
            <Campo etiqueta="Comentario"><AreaTexto rows={2} value={p.vchComentario} onChange={(e) => setP({ ...p, vchComentario: e.target.value })} /></Campo>
          </div>
        )}
      </Modal>
    </div>
  )
}
