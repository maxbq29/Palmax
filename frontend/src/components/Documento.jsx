import { History } from 'lucide-react'
import { Tarjeta } from './ui'
import { fechaHora } from '../format'

export function Historial({ filas }) {
  if (!filas?.length) return null
  return (
    <Tarjeta titulo={<span className="flex items-center gap-2"><History className="h-4 w-4" />Bitácora</span>} className="no-print">
      <ol className="space-y-2 text-sm">
        {filas.map((h) => (
          <li key={h.bigGENBitacoraKey} className="flex gap-3">
            <span className="w-32 shrink-0 text-xs text-stone-400">{fechaHora(h.dtmFecha)}</span>
            <span><b className="font-medium">{h.vchAccion.replaceAll('_', ' ').toLowerCase()}</b>
              {h.vchEstatusNuevo && <> → {h.vchEstatusNuevo.toLowerCase()}</>} · {h.usuario}
              {h.vchComentario && <span className="block text-xs text-stone-500">{h.vchComentario}</span>}</span>
          </li>
        ))}
      </ol>
    </Tarjeta>
  )
}

/** Filtro de estatus en forma de "chips". */
export function FiltroEstatus({ opciones, valor, onChange }) {
  return (
    <div className="flex flex-wrap gap-1">
      {[['', 'Todos'], ...opciones].map(([k, l]) => (
        <button key={k} onClick={() => onChange(k)}
          className={`rounded-full px-2.5 py-1 text-xs ${valor === k ? 'bg-palma-700 text-white' : 'bg-stone-100 text-stone-600 hover:bg-stone-200'}`}>{l}</button>
      ))}
    </div>
  )
}

export const ESTATUS_DOC = [['PENDIENTE', 'Pendientes'], ['AUTORIZADA', 'Autorizadas'], ['PARCIAL', 'Parciales'], ['COMPLETA', 'Completas'], ['RECHAZADA', 'Rechazadas'], ['CANCELADA', 'Canceladas']]
