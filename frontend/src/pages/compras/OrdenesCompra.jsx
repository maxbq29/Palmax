import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Plus } from 'lucide-react'
import { api, qs } from '../../api'
import { useAuth } from '../../auth'
import { ESTATUS_DOC, FiltroEstatus } from '../../components/Documento'
import Tabla from '../../components/Tabla'
import { Boton, Encabezado, Estatus, useAvisos } from '../../components/ui'
import { dinero, fecha } from '../../format'

export default function OrdenesCompra() {
  const { puede } = useAuth()
  const navegar = useNavigate()
  const avisar = useAvisos()
  const [estatus, setEstatus] = useState('')
  const [filas, setFilas] = useState([])
  const [cargando, setCargando] = useState(true)

  useEffect(() => {
    setCargando(true)
    api('/api/ordenes-compra' + qs({ estatus })).then(setFilas).catch((e) => avisar(e.message, 'error')).finally(() => setCargando(false))
  }, [estatus, avisar])

  return (
    <div>
      <Encabezado titulo="Órdenes de compra" subtitulo="Órdenes de compra de materiales y servicios">
        {puede('COM_ORDEN_COMPRA', 'ALTA') && <Boton icono={Plus} onClick={() => navegar('/compras/ordenes/nueva')}>Nueva orden de compra</Boton>}
      </Encabezado>
      <div className="mb-3"><FiltroEstatus opciones={ESTATUS_DOC} valor={estatus} onChange={setEstatus} /></div>
      <Tabla filas={filas} cargando={cargando} exportar={puede('COM_ORDEN_COMPRA', 'EXPORTAR')} nombre="Ordenes de compra"
        onFila={(f) => navegar(`/compras/ordenes/${f.intCOMMastOrdenCompraKey}`)}
        columnas={[
          { clave: 'vchFolio', titulo: 'Folio', render: (f) => <b className="text-palma-700">{f.vchFolio}</b>, valor: (f) => f.vchFolio },
          { clave: 'dteFecha', titulo: 'Fecha', valor: (f) => fecha(f.dteFecha) },
          { clave: 'tipo', titulo: 'Tipo' }, { clave: 'proveedor', titulo: 'Proveedor' }, { clave: 'comprador', titulo: 'Comprador' },
          { clave: 'dteFechaEntrega', titulo: 'Entrega', valor: (f) => fecha(f.dteFechaEntrega) },
          { clave: 'decTotal', titulo: 'Total', num: true, valor: (f) => `${dinero(f.decTotal)} ${f.moneda}` },
          { clave: 'decTotalMonedaBase', titulo: 'Total MXN', num: true, valor: (f) => dinero(f.decTotalMonedaBase) },
          { clave: 'estatus', titulo: 'Estatus', render: (f) => <Estatus estatus={f.estatus} />, valor: (f) => f.estatus?.nombre },
        ]} />
    </div>
  )
}
