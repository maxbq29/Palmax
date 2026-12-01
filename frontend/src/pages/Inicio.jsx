import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ClipboardCheck, FileSignature } from 'lucide-react'
import { api } from '../api'
import { useAuth } from '../auth'
import { Cargando, Encabezado, Tarjeta, Vacio } from '../components/ui'
import { dinero, fecha } from '../format'

const COLOR = { amber: 'bg-amber-500', blue: 'bg-sky-500', indigo: 'bg-indigo-500', green: 'bg-emerald-500', gray: 'bg-stone-400', red: 'bg-red-500' }

function Resumen({ titulo, datos }) {
  const total = (datos || []).reduce((s, d) => s + d.total, 0)
  return (
    <Tarjeta titulo={titulo}>
      {!datos?.length ? <Vacio /> : (
        <div className="space-y-2">
          {datos.sort((a, b) => b.total - a.total).map((d) => (
            <div key={d.clave} className="flex items-center gap-2 text-sm">
              <span className="w-24 text-stone-600">{d.nombre}</span>
              <div className="h-2 flex-1 rounded-full bg-stone-100">
                <div className={`h-2 rounded-full ${COLOR[d.color] || 'bg-stone-400'}`} style={{ width: `${(d.total / total) * 100}%` }} />
              </div>
              <span className="w-8 text-right font-medium tabular-nums">{d.total}</span>
            </div>
          ))}
        </div>
      )}
    </Tarjeta>
  )
}

export default function Inicio() {
  const { sesion } = useAuth()
  const [datos, setDatos] = useState(null)
  useEffect(() => { api('/api/inicio').then(setDatos).catch(() => setDatos({ requisicionesPorAutorizar: [], ordenesPorAutorizar: [], resumen: {} })) }, [])
  if (!datos) return <Cargando />
  return (
    <div className="space-y-4">
      <Encabezado titulo={`Hola, ${sesion.nombre.split(' ')[0]}`} subtitulo="Pendientes y resumen de compras" />
      <div className="grid gap-4 lg:grid-cols-2">
        <Tarjeta titulo={<span className="flex items-center gap-2"><ClipboardCheck className="h-4 w-4 text-palma-600" />Requisiciones por autorizar ({datos.requisicionesPorAutorizar.length})</span>}>
          {!datos.requisicionesPorAutorizar.length ? <Vacio texto="No tiene requisiciones pendientes" /> : (
            <ul className="divide-y divide-stone-100 text-sm">
              {datos.requisicionesPorAutorizar.map((r) => (
                <li key={r.id}><Link to={`/compras/requisiciones/${r.id}`} className="flex items-center justify-between gap-2 py-2 hover:text-palma-700">
                  <span><b>{r.folio}</b> · {r.centro}<br /><span className="text-xs text-stone-500">{r.solicitante} · {fecha(r.fecha)}</span></span>
                  <span className="tabular-nums">${dinero(r.total)}</span>
                </Link></li>
              ))}
            </ul>
          )}
        </Tarjeta>
        <Tarjeta titulo={<span className="flex items-center gap-2"><FileSignature className="h-4 w-4 text-palma-600" />Órdenes de compra por autorizar ({datos.ordenesPorAutorizar.length})</span>}>
          {!datos.ordenesPorAutorizar.length ? <Vacio texto="No tiene órdenes de compra pendientes" /> : (
            <ul className="divide-y divide-stone-100 text-sm">
              {datos.ordenesPorAutorizar.map((o) => (
                <li key={o.id}><Link to={`/compras/ordenes/${o.id}`} className="flex items-center justify-between gap-2 py-2 hover:text-palma-700">
                  <span><b>{o.folio}</b> · {o.proveedor}<br /><span className="text-xs text-stone-500">{o.nivel} · {fecha(o.fecha)}</span></span>
                  <span className="tabular-nums">${dinero(o.totalMonedaBase)} MXN</span>
                </Link></li>
              ))}
            </ul>
          )}
        </Tarjeta>
        {datos.resumen.REQ && <Resumen titulo="Requisiciones por estatus" datos={datos.resumen.REQ} />}
        {datos.resumen.OC && <Resumen titulo="Órdenes de compra por estatus" datos={datos.resumen.OC} />}
      </div>
    </div>
  )
}
