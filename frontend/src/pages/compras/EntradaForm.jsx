import { useEffect, useState } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { Save } from 'lucide-react'
import { api } from '../../api'
import { AreaTexto, Boton, Campo, Cargando, Encabezado, Entrada, Selector, Tarjeta, useAvisos } from '../../components/ui'
import { cantidad, dinero, hoy } from '../../format'
import { TITULO_ENTRADA } from './Entradas'

export default function EntradaForm() {
  const { tipo } = useParams()
  const [params] = useSearchParams()
  const navegar = useNavigate()
  const avisar = useAvisos()
  const esServicio = tipo === 'SER'
  const [ordenes, setOrdenes] = useState(null)
  const [ocId, setOcId] = useState(params.get('oc') ? Number(params.get('oc')) : null)
  const [oc, setOc] = useState(null)
  const [h, setH] = useState({ dteFecha: hoy(), intINVAlmacenLink: null, vchFactura: '', vchRemision: '', vchObservaciones: '' })
  const [valores, setValores] = useState({})
  const [guardando, setGuardando] = useState(false)

  useEffect(() => { api(`/api/entradas/ordenes-pendientes?tipo=${tipo}`).then(setOrdenes).catch((e) => avisar(e.message, 'error')) }, [tipo, avisar])
  useEffect(() => {
    setOc(null); setValores({})
    if (ocId) api(`/api/ordenes-compra/${ocId}`).then(setOc).catch((e) => avisar(e.message, 'error'))
  }, [ocId, avisar])

  if (!ordenes) return <Cargando />
  const set = (k) => (v) => setH((x) => ({ ...x, [k]: v?.target ? v.target.value : v }))
  const pendientes = (oc?.partidas || []).filter((p) => Number(p.decCantidadPendiente) > 0)
  const recibirTodo = () => setValores(Object.fromEntries(pendientes.map((p) => [p.intCOMDetOrdenCompraKey,
    esServicio ? String(Math.round((100 - Number(p.decPorcentajeRecibido)) * 10000) / 10000) : String(Number(p.decCantidadPendiente))])))
  const importe = (p) => {
    const v = Number(valores[p.intCOMDetOrdenCompraKey]) || 0
    const cant = esServicio ? Number(p.decCantidad) * v / 100 : v
    return cant * Number(p.decPrecioUnitario)
  }
  const total = pendientes.reduce((s, p) => s + importe(p), 0)

  const guardar = async () => {
    const partidas = pendientes.filter((p) => Number(valores[p.intCOMDetOrdenCompraKey]) > 0).map((p) => ({
      intCOMDetOrdenCompraLink: p.intCOMDetOrdenCompraKey,
      [esServicio ? 'decPorcentajeAvance' : 'decCantidad']: Number(valores[p.intCOMDetOrdenCompraKey]),
    }))
    if (!partidas.length) return avisar('Indique al menos una cantidad a recibir', 'error')
    setGuardando(true)
    try {
      const r = await api('/api/entradas', { method: 'POST', body: { ...h, intCOMMastOrdenCompraLink: ocId, partidas } })
      avisar(`Entrada ${r.folio} registrada. La OC quedó en estatus ${r.estatusOC.toLowerCase()}`)
      navegar(`/compras/entradas/${tipo}/${r.id}`)
    } catch (e) { avisar(e.message, 'error') } finally { setGuardando(false) }
  }

  return (
    <div className="space-y-4">
      <Encabezado titulo={`Nueva ${TITULO_ENTRADA[tipo].toLowerCase().replace('entradas', 'entrada')}`}>
        <Boton variante="secundario" onClick={() => navegar(-1)}>Cancelar</Boton>
        <Boton icono={Save} cargando={guardando} disabled={!oc} onClick={guardar}>Registrar entrada</Boton>
      </Encabezado>
      <Tarjeta titulo="Datos de la entrada">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Campo etiqueta="Orden de compra" requerido className="sm:col-span-2">
            <Selector value={ocId} onChange={setOcId} vacio={ordenes.length ? 'Seleccione...' : 'No hay órdenes pendientes de recibir'}
              opciones={ordenes.map((o) => ({ value: o.intCOMMastOrdenCompraKey, label: `${o.vchFolio} · ${o.proveedor} · $${dinero(o.decTotal)} ${o.moneda} (${o.estatus?.nombre})` }))} />
          </Campo>
          {!esServicio && <Campo etiqueta="Almacén" requerido><Selector catalogo="INV_ALMACEN" value={h.intINVAlmacenLink} onChange={set('intINVAlmacenLink')} /></Campo>}
          <Campo etiqueta="Fecha"><Entrada type="date" value={h.dteFecha} onChange={set('dteFecha')} /></Campo>
          <Campo etiqueta="Factura"><Entrada value={h.vchFactura} onChange={set('vchFactura')} /></Campo>
          {!esServicio && <Campo etiqueta="Remisión"><Entrada value={h.vchRemision} onChange={set('vchRemision')} /></Campo>}
          <Campo etiqueta="Observaciones" className="sm:col-span-2"><AreaTexto rows={1} value={h.vchObservaciones} onChange={set('vchObservaciones')} /></Campo>
        </div>
      </Tarjeta>
      {oc && (
        <Tarjeta titulo={`Partidas de ${oc.vchFolio}`} acciones={<Boton variante="secundario" onClick={recibirTodo}>{esServicio ? 'Completar al 100%' : 'Recibir todo lo pendiente'}</Boton>}>
          <div className="-m-4 overflow-x-auto">
            <table className="tabla w-full text-sm">
              <thead><tr><th>#</th><th>Descripción</th><th className="text-right">Ordenado</th>
                <th className="text-right">{esServicio ? 'Avance acumulado' : 'Recibido'}</th>
                {!esServicio && <th className="text-right">Pendiente</th>}
                <th className="text-right">{esServicio ? '% de avance a recibir' : 'Cantidad a recibir'}</th>
                <th className="text-right">Precio</th><th className="text-right">Importe</th></tr></thead>
              <tbody>
                {pendientes.map((p) => (
                  <tr key={p.intCOMDetOrdenCompraKey}>
                    <td>{p.intPartida}</td><td>{p.codigo} · {p.vchDescripcion}</td>
                    <td className="num">{cantidad(p.decCantidad)} {p.unidad}</td>
                    <td className="num">{esServicio ? `${Number(p.decPorcentajeRecibido)}%` : cantidad(p.decCantidadRecibida)}</td>
                    {!esServicio && <td className="num">{cantidad(p.decCantidadPendiente)}</td>}
                    <td className="text-right"><Entrada type="number" min="0" step="any" className="ml-auto w-28 text-right" value={valores[p.intCOMDetOrdenCompraKey]}
                      onChange={(e) => setValores((v) => ({ ...v, [p.intCOMDetOrdenCompraKey]: e.target.value }))} /></td>
                    <td className="num">{dinero(p.decPrecioUnitario)}</td><td className="num">{dinero(importe(p))}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <div className="p-4 text-right text-sm">Subtotal a recibir: <b className="tabular-nums">${dinero(total)} {oc.moneda}</b></div>
          </div>
        </Tarjeta>
      )}
    </div>
  )
}
