import { useEffect, useState } from 'react'
import { api, qs } from '../../api'
import { useAuth } from '../../auth'
import Tabla from '../../components/Tabla'
import { Encabezado, Entrada, Selector, cx, useAvisos } from '../../components/ui'
import { cantidad, dinero, fechaHora } from '../../format'

export default function Kardex() {
  const { puede } = useAuth()
  const avisar = useAvisos()
  const [f, setF] = useState({ almacen: null, material: null, desde: '', hasta: '' })
  const [filas, setFilas] = useState([])
  const [cargando, setCargando] = useState(true)

  useEffect(() => {
    setCargando(true)
    api('/api/inventario/kardex' + qs(f)).then(setFilas).catch((e) => avisar(e.message, 'error')).finally(() => setCargando(false))
  }, [f, avisar])

  return (
    <div>
      <Encabezado titulo="Kardex" subtitulo="Movimientos de inventario por almacén y material" />
      <div className="mb-3 grid gap-2 sm:grid-cols-4">
        <Selector catalogo="INV_ALMACEN" value={f.almacen} vacio="Todos los almacenes" onChange={(v) => setF({ ...f, almacen: v })} />
        <Selector catalogo="INV_MATERIAL" value={f.material} vacio="Todos los materiales" onChange={(v) => setF({ ...f, material: v })} />
        <Entrada type="date" value={f.desde} onChange={(e) => setF({ ...f, desde: e.target.value })} title="Desde" />
        <Entrada type="date" value={f.hasta} onChange={(e) => setF({ ...f, hasta: e.target.value })} title="Hasta" />
      </div>
      <Tabla filas={filas} cargando={cargando} exportar={puede('INV_KARDEX', 'EXPORTAR')} nombre="Kardex"
        columnas={[
          { clave: 'dtmFecha', titulo: 'Fecha', valor: (x) => fechaHora(x.dtmFecha) }, { clave: 'almacen', titulo: 'Almacén' },
          { clave: 'material', titulo: 'Material' }, { clave: 'tipo', titulo: 'Movimiento' }, { clave: 'vchFolioDocumento', titulo: 'Documento' },
          { clave: 'decCantidad', titulo: 'Cantidad', num: true, valor: (x) => cantidad(x.decCantidad),
            render: (x) => <span className={cx(Number(x.decCantidad) < 0 ? 'text-red-600' : 'text-emerald-700')}>{cantidad(x.decCantidad)}</span> },
          { clave: 'decCostoUnitario', titulo: 'Costo unit.', num: true, valor: (x) => dinero(x.decCostoUnitario) },
          { clave: 'decImporte', titulo: 'Importe', num: true, valor: (x) => dinero(x.decImporte) },
          { clave: 'decExistenciaResultante', titulo: 'Existencia', num: true, valor: (x) => cantidad(x.decExistenciaResultante) },
        ]} />
    </div>
  )
}
