import { useMemo, useState } from 'react'
import { ChevronLeft, ChevronRight, Download, Search } from 'lucide-react'
import { Boton, Cargando, Vacio, cx } from './ui'

function texto(col, fila) {
  const v = col.valor ? col.valor(fila) : fila[col.clave]
  return v === null || v === undefined ? '' : typeof v === 'boolean' ? (v ? 'Sí' : 'No') : String(v)
}

export function exportarCSV(columnas, filas, nombre) {
  const esc = (s) => `"${String(s).replace(/"/g, '""')}"`
  const lineas = [columnas.map((c) => esc(c.titulo)).join(',')]
  filas.forEach((f) => lineas.push(columnas.map((c) => esc(texto(c, f))).join(',')))
  const blob = new Blob(['﻿' + lineas.join('\r\n')], { type: 'text/csv;charset=utf-8' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `${nombre || 'exportacion'}.csv`
  a.click()
}

/**
 * columnas: [{ clave, titulo, render?(fila), valor?(fila) (texto para buscar/exportar), num?: bool, className? }]
 */
export default function Tabla({ columnas, filas, cargando, onFila, exportar, nombre, herramientas, porPagina = 50, vacio }) {
  const [busqueda, setBusqueda] = useState('')
  const [pagina, setPagina] = useState(0)
  const filtradas = useMemo(() => {
    const q = busqueda.trim().toLowerCase()
    if (!q) return filas || []
    return (filas || []).filter((f) => columnas.some((c) => texto(c, f).toLowerCase().includes(q)))
  }, [filas, busqueda, columnas])
  const paginas = Math.max(1, Math.ceil(filtradas.length / porPagina))
  const actual = Math.min(pagina, paginas - 1)
  const visibles = filtradas.slice(actual * porPagina, (actual + 1) * porPagina)

  return (
    <div className="rounded-lg border border-stone-200 bg-white shadow-sm">
      <div className="no-print flex flex-wrap items-center gap-2 border-b border-stone-100 p-2.5">
        <div className="relative w-full sm:w-72">
          <Search className="pointer-events-none absolute left-2.5 top-2 h-4 w-4 text-stone-400" />
          <input className="input pl-8" placeholder="Buscar..." value={busqueda} onChange={(e) => { setBusqueda(e.target.value); setPagina(0) }} />
        </div>
        <div className="flex flex-1 flex-wrap items-center justify-end gap-2">
          {herramientas}
          {exportar && <Boton variante="secundario" icono={Download} onClick={() => exportarCSV(columnas.filter((c) => !c.sinExportar), filtradas, nombre)}>Exportar</Boton>}
        </div>
      </div>
      <div className="overflow-x-auto">
        {cargando ? <Cargando /> : filtradas.length === 0 ? <Vacio texto={vacio} /> : (
          <table className="tabla w-full text-sm">
            <thead><tr>{columnas.map((c) => <th key={c.clave || c.titulo} className={cx(c.num && 'text-right', c.className)}>{c.titulo}</th>)}</tr></thead>
            <tbody>
              {visibles.map((f, i) => (
                <tr key={i} onClick={onFila ? () => onFila(f) : undefined} className={cx(onFila && 'cursor-pointer hover:bg-palma-50', f.bitActivo === false && 'text-stone-400')}>
                  {columnas.map((c) => (
                    <td key={c.clave || c.titulo} className={cx(c.num && 'num', c.className)}>{c.render ? c.render(f) : texto(c, f)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
      {filtradas.length > porPagina && (
        <div className="no-print flex items-center justify-end gap-2 border-t border-stone-100 px-3 py-2 text-xs text-stone-500">
          <span>{filtradas.length} registros</span>
          <Boton variante="fantasma" icono={ChevronLeft} disabled={actual === 0} onClick={() => setPagina(actual - 1)} />
          <span>{actual + 1} / {paginas}</span>
          <Boton variante="fantasma" icono={ChevronRight} disabled={actual >= paginas - 1} onClick={() => setPagina(actual + 1)} />
        </div>
      )}
    </div>
  )
}
