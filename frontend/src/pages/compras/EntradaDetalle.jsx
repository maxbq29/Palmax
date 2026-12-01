import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, Ban, Printer } from 'lucide-react'
import { api } from '../../api'
import { Historial } from '../../components/Documento'
import { Boton, Cargando, Dato, DialogoMotivo, Encabezado, Estatus, Tarjeta, useAvisos } from '../../components/ui'
import { cantidad, dinero, fecha } from '../../format'
import { TITULO_ENTRADA } from './Entradas'

export default function EntradaDetalle() {
  const { tipo, id } = useParams()
  const navegar = useNavigate()
  const avisar = useAvisos()
  const [e, setE] = useState(null)
  const [cancelar, setCancelar] = useState(false)
  const cargar = useCallback(() => api(`/api/entradas/${id}`).then(setE).catch((x) => avisar(x.message, 'error')), [id, avisar])
  useEffect(() => { cargar() }, [cargar])
  if (!e) return <Cargando />
  const esServicio = e.tipoClave === 'SER'

  const confirmarCancelacion = async (motivo) => {
    try { await api(`/api/entradas/${id}/cancelar`, { method: 'POST', body: { motivo } }); avisar('Entrada cancelada'); setCancelar(false); cargar() } catch (x) { avisar(x.message, 'error') }
  }

  return (
    <div className="space-y-4">
      <Encabezado titulo={<span className="flex items-center gap-3">Entrada {e.vchFolio} <Estatus estatus={e.estatus} /></span>} subtitulo={TITULO_ENTRADA[tipo]}>
        <Boton variante="secundario" icono={ArrowLeft} onClick={() => navegar(`/compras/entradas/${tipo}`)}>Regresar</Boton>
        <Boton variante="secundario" icono={Printer} onClick={() => window.print()}>Imprimir</Boton>
        {e.acciones.includes('CANCELAR') && <Boton variante="peligro" icono={Ban} onClick={() => setCancelar(true)}>Cancelar entrada</Boton>}
      </Encabezado>
      <Tarjeta>
        <dl className="grid gap-4 sm:grid-cols-3 lg:grid-cols-6">
          <Dato etiqueta="Fecha">{fecha(e.dteFecha)}</Dato>
          <Dato etiqueta="Orden de compra"><Link className="text-palma-700 hover:underline" to={`/compras/ordenes/${e.intCOMMastOrdenCompraLink}`}>{e.ordenCompra}</Link></Dato>
          <Dato etiqueta="Proveedor">{e.proveedor}</Dato>
          {!esServicio && <Dato etiqueta="Almacén">{e.almacen}</Dato>}
          <Dato etiqueta="Factura">{e.vchFactura}</Dato>
          {!esServicio && <Dato etiqueta="Remisión">{e.vchRemision}</Dato>}
          <Dato etiqueta="Subtotal">${dinero(e.decSubtotal)} {e.moneda}</Dato>
          {e.moneda !== 'MXN' && <Dato etiqueta="Subtotal MXN">${dinero(e.decSubtotalMonedaBase)} <span className="text-xs text-stone-500">(T.C. {Number(e.decTipoCambio).toFixed(4)})</span></Dato>}
          {e.vchObservaciones && <Dato etiqueta="Observaciones">{e.vchObservaciones}</Dato>}
          {e.vchMotivoCancelacion && <Dato etiqueta="Motivo de cancelación">{e.vchMotivoCancelacion}</Dato>}
        </dl>
      </Tarjeta>
      <Tarjeta titulo="Partidas recibidas">
        <div className="-m-4 overflow-x-auto">
          <table className="tabla w-full text-sm">
            <thead><tr><th>#</th><th>Descripción</th><th className="text-right">Cantidad OC</th>
              {esServicio && <th className="text-right">% avance</th>}<th className="text-right">Cantidad recibida</th><th>U.M.</th>
              <th className="text-right">Precio</th><th className="text-right">Costo unit. MXN</th><th className="text-right">Subtotal</th></tr></thead>
            <tbody>
              {e.partidas.map((p) => (
                <tr key={p.intCOMDetEntradaKey}>
                  <td>{p.intPartida}</td><td>{p.vchDescripcion}</td><td className="num">{cantidad(p.decCantidadOC)}</td>
                  {esServicio && <td className="num">{Number(p.decPorcentajeAvance)}%</td>}
                  <td className="num">{cantidad(p.decCantidad)}</td><td>{p.unidad}</td><td className="num">{dinero(p.decPrecioUnitario)}</td>
                  <td className="num">{cantidad(p.decCostoUnitarioMonedaBase)}</td><td className="num">{dinero(p.decSubtotal)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Tarjeta>
      <Historial filas={e.historial} />
      <DialogoMotivo abierto={cancelar} titulo={`Cancelar entrada ${e.vchFolio}`} variante="peligro" textoBoton="Cancelar entrada"
        onCerrar={() => setCancelar(false)} onAceptar={confirmarCancelacion} />
    </div>
  )
}
