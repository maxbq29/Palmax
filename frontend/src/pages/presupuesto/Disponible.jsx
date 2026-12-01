import { useEffect, useState } from 'react'
import { api, qs } from '../../api'
import { useAuth } from '../../auth'
import Tabla from '../../components/Tabla'
import { Encabezado, Selector, cx, useAvisos } from '../../components/ui'
import { dinero } from '../../format'

const anioActual = new Date().getFullYear()
const ANIOS = [anioActual - 1, anioActual, anioActual + 1].map((a) => ({ value: a, label: String(a) }))
const MESES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'].map((m, i) => ({ value: i + 1, label: m }))
const CONCEPTOS = [['presupuesto', 'Presupuesto'], ['requisitado', 'Requisitado'], ['comprometido', 'Comprometido'], ['ejercido', 'Ejercido'], ['disponible', 'Disponible']]

function Barra({ f }) {
  const p = Number(f.presupuesto) || 0
  if (!p) return <span className="text-xs text-red-600">Sin presupuesto</span>
  const seg = (v) => `${Math.min(100, (Number(v) / p) * 100)}%`
  const uso = ((Number(f.ejercido) + Number(f.comprometido) + Number(f.requisitado)) / p) * 100
  return (
    <div className="flex w-36 items-center gap-2">
      <div className="flex h-2 flex-1 overflow-hidden rounded-full bg-stone-100">
        <div className="bg-palma-600" style={{ width: seg(f.ejercido) }} />
        <div className="bg-amber-400" style={{ width: seg(f.comprometido) }} />
        <div className="bg-sky-300" style={{ width: seg(f.requisitado) }} />
      </div>
      <span className={cx('w-10 text-right text-xs tabular-nums', uso > 100 ? 'text-red-600' : 'text-stone-500')}>{uso.toFixed(0)}%</span>
    </div>
  )
}

export default function Disponible() {
  const { puede } = useAuth()
  const avisar = useAvisos()
  const [f, setF] = useState({ anio: anioActual, mes: null, centro: null })
  const [filas, setFilas] = useState([])
  const [cargando, setCargando] = useState(true)

  useEffect(() => {
    setCargando(true)
    api('/api/presupuesto/disponible' + qs(f)).then(setFilas).catch((e) => avisar(e.message, 'error')).finally(() => setCargando(false))
  }, [f, avisar])

  const totales = Object.fromEntries(CONCEPTOS.map(([k]) => [k, filas.reduce((s, x) => s + Number(x[k]), 0)]))
  return (
    <div>
      <Encabezado titulo="Disponible presupuestal" subtitulo="Montos en MXN sin impuestos. Requisitado = requisiciones sin OC; comprometido = OC sin recibir; ejercido = entradas registradas" />
      <div className="mb-3 grid gap-2 sm:grid-cols-3 lg:max-w-3xl">
        <Selector opciones={ANIOS} value={f.anio} vacio="Año" onChange={(v) => v && setF({ ...f, anio: v })} />
        <Selector opciones={MESES} value={f.mes} vacio="Todo el año" onChange={(v) => setF({ ...f, mes: v })} />
        <Selector catalogo="PTO_CENTRO_COSTO" value={f.centro} vacio="Todos los centros de costos" onChange={(v) => setF({ ...f, centro: v })} />
      </div>
      <div className="mb-3 grid gap-3 sm:grid-cols-5">
        {CONCEPTOS.map(([k, l]) => (
          <div key={k} className="rounded-lg border border-stone-200 bg-white p-3 shadow-sm">
            <div className="text-xs text-stone-500">{l}</div>
            <div className={cx('text-lg font-semibold tabular-nums', k === 'disponible' && totales[k] < 0 && 'text-red-600')}>${dinero(totales[k])}</div>
          </div>
        ))}
      </div>
      <Tabla filas={filas} cargando={cargando} exportar={puede('PTO_DISPONIBLE', 'EXPORTAR')} nombre="Disponible presupuestal"
        columnas={[
          { clave: 'centro', titulo: 'Centro de costos' }, { clave: 'cuenta', titulo: 'Cuenta' },
          ...CONCEPTOS.map(([k, l]) => ({ clave: k, titulo: l, num: true, valor: (x) => dinero(x[k]),
            render: k === 'disponible' ? (x) => <span className={Number(x.disponible) < 0 ? 'font-medium text-red-600' : ''}>{dinero(x.disponible)}</span> : undefined })),
          { clave: '_uso', titulo: 'Uso', sinExportar: true, render: (x) => <Barra f={x} /> },
        ]} />
      <div className="mt-2 flex gap-4 text-xs text-stone-500">
        <span className="flex items-center gap-1"><i className="h-2 w-3 rounded bg-palma-600" />Ejercido</span>
        <span className="flex items-center gap-1"><i className="h-2 w-3 rounded bg-amber-400" />Comprometido</span>
        <span className="flex items-center gap-1"><i className="h-2 w-3 rounded bg-sky-300" />Requisitado</span>
      </div>
    </div>
  )
}
