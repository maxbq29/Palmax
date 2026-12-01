import { useEffect, useState } from 'react'
import { AlertTriangle } from 'lucide-react'
import { api, qs } from '../../api'
import { useAuth } from '../../auth'
import Tabla from '../../components/Tabla'
import { Cargando, Encabezado, Modal, Selector, useAvisos } from '../../components/ui'
import { cantidad, dinero, fechaHora } from '../../format'

export default function Existencias() {
  const { puede } = useAuth()
  const avisar = useAvisos()
  const [almacen, setAlmacen] = useState(null)
  const [filas, setFilas] = useState([])
  const [cargando, setCargando] = useState(true)
  const [capas, setCapas] = useState(null)

  useEffect(() => {
    setCargando(true)
    api('/api/inventario/existencias' + qs({ almacen })).then(setFilas).catch((e) => avisar(e.message, 'error')).finally(() => setCargando(false))
  }, [almacen, avisar])

  const verCapas = async (f) => {
    setCapas({ fila: f, datos: null })
    try { setCapas({ fila: f, datos: await api(`/api/inventario/capas?almacen=${f.intINVAlmacenLink}&material=${f.intINVMaterialLink}`) }) } catch (e) { avisar(e.message, 'error') }
  }
  const valor = filas.reduce((s, f) => s + Number(f.decImporte), 0)

  return (
    <div>
      <Encabezado titulo="Existencias" subtitulo={`Inventario valuado con PEPS · Valor total: $${dinero(valor)} MXN`}>
        <div className="w-72"><Selector catalogo="INV_ALMACEN" value={almacen} vacio="Todos los almacenes" onChange={setAlmacen} /></div>
      </Encabezado>
      <Tabla filas={filas} cargando={cargando} onFila={verCapas} exportar={puede('INV_EXISTENCIA', 'EXPORTAR')} nombre="Existencias"
        columnas={[
          { clave: 'almacen', titulo: 'Almacén' }, { clave: 'clave', titulo: 'Clave' }, { clave: 'material', titulo: 'Material' }, { clave: 'familia', titulo: 'Familia' },
          { clave: 'decCantidad', titulo: 'Existencia', num: true, valor: (f) => cantidad(f.decCantidad),
            render: (f) => <span className="inline-flex items-center gap-1">{f.bajoMinimo && <AlertTriangle className="h-3.5 w-3.5 text-amber-500" title="Bajo el mínimo" />}{cantidad(f.decCantidad)}</span> },
          { clave: 'unidad', titulo: 'U.M.' },
          { clave: 'decStockMinimo', titulo: 'Mínimo', num: true, valor: (f) => cantidad(f.decStockMinimo) },
          { clave: 'decCostoPromedio', titulo: 'Costo promedio', num: true, valor: (f) => dinero(f.decCostoPromedio) },
          { clave: 'decImporte', titulo: 'Valor', num: true, valor: (f) => dinero(f.decImporte) },
          { clave: 'dtmUltimoMovimiento', titulo: 'Último movimiento', valor: (f) => fechaHora(f.dtmUltimoMovimiento) },
        ]} />
      <Modal abierto={!!capas} titulo={capas ? `Capas PEPS · ${capas.fila.clave} ${capas.fila.material}` : ''} onCerrar={() => setCapas(null)}>
        {!capas?.datos ? <Cargando /> : (
          <table className="tabla w-full text-sm">
            <thead><tr><th>Orden de salida</th><th>Fecha</th><th>Entrada</th><th className="text-right">Original</th><th className="text-right">Disponible</th><th className="text-right">Costo unit.</th></tr></thead>
            <tbody>
              {capas.datos.map((c, i) => (
                <tr key={c.intINVCapaInventarioKey}><td>{i + 1}</td><td>{fechaHora(c.dtmFecha)}</td><td>{c.entrada || '—'}</td>
                  <td className="num">{cantidad(c.decCantidadOriginal)}</td><td className="num font-medium">{cantidad(c.decCantidadDisponible)}</td><td className="num">{dinero(c.decCostoUnitario)}</td></tr>
              ))}
            </tbody>
          </table>
        )}
      </Modal>
    </div>
  )
}
