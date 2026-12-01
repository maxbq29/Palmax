import { useEffect, useMemo, useState } from 'react'
import { useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { Save } from 'lucide-react'
import { api } from '../../api'
import { AreaTexto, Boton, Campo, Cargando, Encabezado, Entrada, Selector, Tarjeta, cx, useAvisos, useOpciones } from '../../components/ui'
import { cantidad, dinero, redondear } from '../../format'

function calcular(p) {
  const sub = redondear((Number(p.decCantidad) || 0) * (Number(p.decPrecioUnitario) || 0))
  const iva = redondear(sub * (Number(p.decTasaIVA) || 0) / 100)
  const riva = redondear(sub * (Number(p.decTasaRetencionIVA) || 0) / 100)
  const risr = redondear(sub * (Number(p.decTasaRetencionISR) || 0) / 100)
  return { sub, iva, riva, risr, total: redondear(sub + iva - riva - risr) }
}

export default function OrdenCompraForm() {
  const { id } = useParams()
  const [params] = useSearchParams()
  const navegar = useNavigate()
  const avisar = useAvisos()
  const tipos = useOpciones('COM_TIPO_COMPRA')
  const [pendientes, setPendientes] = useState(null)
  const [tipo, setTipo] = useState(null)
  const [sel, setSel] = useState({}) // intCOMDetRequisicionKey -> datos partida
  const [extra, setExtra] = useState({}) // cantidad ya incluida en esta OC (edición)
  const [h, setH] = useState({ dteFechaEntrega: '', intCOMMastProveedorLink: null, intGENMonedaLink: null, intGENCondicionPagoLink: null,
    intGENFormaPagoLink: null, intGENUbicacionLink: null, intCOMDetRequisicionCotizacionLink: null, vchObservaciones: '' })
  const [cotizaciones, setCotizaciones] = useState([])
  const [folio, setFolio] = useState('')
  const [guardando, setGuardando] = useState(false)

  useEffect(() => {
    (async () => {
      try {
        let lista = await api('/api/requisiciones/partidas-pendientes')
        if (id) {
          const o = await api(`/api/ordenes-compra/${id}`)
          setFolio(o.vchFolio)
          setTipo(o.intCOMTipoCompraLink)
          const enLista = new Set(lista.map((x) => x.intCOMDetRequisicionKey))
          const faltantes = o.partidas.filter((p) => !enLista.has(p.intCOMDetRequisicionLink)).map((p) => ({
            intCOMDetRequisicionKey: p.intCOMDetRequisicionLink, intCOMMastRequisicionKey: p.intCOMMastRequisicionKey, vchFolio: p.requisicion,
            intCOMTipoCompraLink: o.intCOMTipoCompraLink, articulo: p.codigo, vchDescripcion: p.vchDescripcion, unidad: p.unidad,
            centro: p.centro, cuenta: p.cuenta, decCantidadPendiente: 0, decPrecioEstimado: p.decPrecioUnitario,
          }))
          lista = [...lista, ...faltantes]
          setExtra(Object.fromEntries(o.partidas.map((p) => [p.intCOMDetRequisicionLink, Number(p.decCantidad)])))
          setSel(Object.fromEntries(o.partidas.map((p) => [p.intCOMDetRequisicionLink, {
            decCantidad: Number(p.decCantidad), decPrecioUnitario: Number(p.decPrecioUnitario), decTasaIVA: Number(p.decTasaIVA),
            decTasaRetencionIVA: Number(p.decTasaRetencionIVA), decTasaRetencionISR: Number(p.decTasaRetencionISR) }])))
          setH({ dteFechaEntrega: o.dteFechaEntrega || '', intCOMMastProveedorLink: o.intCOMMastProveedorLink, intGENMonedaLink: o.intGENMonedaLink,
            intGENCondicionPagoLink: o.intGENCondicionPagoLink, intGENFormaPagoLink: o.intGENFormaPagoLink, intGENUbicacionLink: o.intGENUbicacionLink,
            intCOMDetRequisicionCotizacionLink: o.intCOMDetRequisicionCotizacionLink, vchObservaciones: o.vchObservaciones || '' })
        } else if (params.get('requisicion')) {
          const rid = Number(params.get('requisicion'))
          const deReq = lista.filter((x) => x.intCOMMastRequisicionKey === rid)
          if (deReq.length) {
            setTipo(deReq[0].intCOMTipoCompraLink)
            setSel(Object.fromEntries(deReq.map((x) => [x.intCOMDetRequisicionKey, nuevaPartida(x)])))
          }
        }
        setPendientes(lista)
      } catch (e) { avisar(e.message, 'error') }
    })()
  }, [id]) // eslint-disable-line react-hooks/exhaustive-deps

  const visibles = useMemo(() => (pendientes || []).filter((x) => x.intCOMTipoCompraLink === tipo), [pendientes, tipo])
  const reqIds = useMemo(() => [...new Set(visibles.filter((x) => sel[x.intCOMDetRequisicionKey]).map((x) => x.intCOMMastRequisicionKey))].sort(), [visibles, sel])

  useEffect(() => {
    if (!reqIds.length) { setCotizaciones([]); return }
    api(`/api/ordenes-compra/cotizaciones?requisiciones=${reqIds.join(',')}`).then((cs) => {
      setCotizaciones(cs)
      setH((x) => {
        if (x.intCOMDetRequisicionCotizacionLink && cs.some((c) => c.intCOMDetRequisicionCotizacionKey === x.intCOMDetRequisicionCotizacionLink)) return x
        const elegida = cs.find((c) => c.bitSeleccionada)
        if (elegida) defaultsProveedor(elegida.intCOMMastProveedorLink)
        return elegida ? aplicarCotizacion(x, elegida) : { ...x, intCOMDetRequisicionCotizacionLink: null }
      })
    }).catch(() => setCotizaciones([]))
  }, [reqIds.join(',')]) // eslint-disable-line react-hooks/exhaustive-deps

  if (!pendientes) return <Cargando />

  function nuevaPartida(x) {
    return { decCantidad: Number(x.decCantidadPendiente), decPrecioUnitario: Number(x.decPrecioEstimado), decTasaIVA: 16, decTasaRetencionIVA: 0, decTasaRetencionISR: 0 }
  }
  function aplicarCotizacion(x, c) {
    return { ...x, intCOMDetRequisicionCotizacionLink: c.intCOMDetRequisicionCotizacionKey, intCOMMastProveedorLink: c.intCOMMastProveedorLink, intGENMonedaLink: c.intGENMonedaLink }
  }
  async function defaultsProveedor(v) {
    if (!v) return
    try {
      const p = await api(`/api/proveedores/${v}`)
      setH((x) => ({ ...x, intGENMonedaLink: x.intGENMonedaLink || p.intGENMonedaLink, intGENCondicionPagoLink: p.intGENCondicionPagoLink,
        intGENFormaPagoLink: p.intGENFormaPagoLink }))
    } catch { /* sin permiso de consultar proveedores */ }
  }
  const elegirProveedor = (v) => {
    setH((x) => ({ ...x, intCOMMastProveedorLink: v }))
    defaultsProveedor(v)
  }
  const toggle = (x) => setSel((s) => {
    const n = { ...s }
    if (n[x.intCOMDetRequisicionKey]) delete n[x.intCOMDetRequisicionKey]
    else n[x.intCOMDetRequisicionKey] = nuevaPartida(x)
    return n
  })
  const setP = (k, campo, v) => setSel((s) => ({ ...s, [k]: { ...s[k], [campo]: v } }))
  const set = (k) => (v) => setH((x) => ({ ...x, [k]: v?.target ? v.target.value : v }))
  const filasSel = visibles.filter((x) => sel[x.intCOMDetRequisicionKey])
  const totales = filasSel.reduce((t, x) => {
    const c = calcular(sel[x.intCOMDetRequisicionKey])
    return { sub: t.sub + c.sub, iva: t.iva + c.iva, ret: t.ret + c.riva + c.risr, total: t.total + c.total }
  }, { sub: 0, iva: 0, ret: 0, total: 0 })

  const guardar = async () => {
    setGuardando(true)
    try {
      const cuerpo = { ...h, dteFechaEntrega: h.dteFechaEntrega || null,
        partidas: filasSel.map((x) => ({ intCOMDetRequisicionLink: x.intCOMDetRequisicionKey, ...Object.fromEntries(Object.entries(sel[x.intCOMDetRequisicionKey]).map(([k, v]) => [k, Number(v) || 0])) })) }
      const res = await api(`/api/ordenes-compra${id ? '/' + id : ''}`, { method: id ? 'PUT' : 'POST', body: cuerpo })
      avisar(`Orden de compra ${res.folio} guardada`)
      res.advertencias?.forEach((a) => avisar(a, 'aviso'))
      navegar(`/compras/ordenes/${res.id}`)
    } catch (e) { avisar(e.message, 'error') } finally { setGuardando(false) }
  }

  return (
    <div className="space-y-4">
      <Encabezado titulo={id ? `Modificar orden de compra ${folio}` : 'Nueva orden de compra'} subtitulo="Seleccione partidas de requisiciones autorizadas">
        <Boton variante="secundario" onClick={() => navegar(-1)}>Cancelar</Boton>
        <Boton icono={Save} cargando={guardando} disabled={!filasSel.length} onClick={guardar}>Guardar</Boton>
      </Encabezado>

      <Tarjeta titulo="1. Partidas pendientes de ordenar" acciones={
        <div className="w-56"><Selector opciones={tipos} value={tipo} disabled={!!id} vacio="Tipo de compra..." onChange={(v) => { setTipo(v); setSel({}) }} /></div>}>
        {!tipo ? <p className="text-sm text-stone-500">Seleccione el tipo de compra.</p> : !visibles.length ? <p className="text-sm text-stone-500">No hay partidas autorizadas pendientes.</p> : (
          <div className="-m-4 max-h-80 overflow-auto">
            <table className="tabla w-full text-sm">
              <thead className="sticky top-0"><tr><th /><th>Requisición</th><th>Artículo</th><th>Descripción</th><th>Centro de costos</th><th className="text-right">Pendiente</th><th>U.M.</th><th className="text-right">Precio est.</th></tr></thead>
              <tbody>
                {visibles.map((x) => (
                  <tr key={x.intCOMDetRequisicionKey} className={cx('cursor-pointer', sel[x.intCOMDetRequisicionKey] ? 'bg-palma-50' : 'hover:bg-stone-50')} onClick={() => toggle(x)}>
                    <td><input type="checkbox" readOnly className="accent-palma-700" checked={!!sel[x.intCOMDetRequisicionKey]} /></td>
                    <td className="nw font-medium">{x.vchFolio}</td><td>{x.articulo}</td><td>{x.vchDescripcion}</td><td>{x.centro}</td>
                    <td className="num">{cantidad(Number(x.decCantidadPendiente) + (extra[x.intCOMDetRequisicionKey] || 0))}</td><td>{x.unidad}</td><td className="num">{dinero(x.decPrecioEstimado)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Tarjeta>

      <Tarjeta titulo="2. Datos de la orden de compra">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Campo etiqueta="Cotización seleccionada" requerido className="sm:col-span-2">
            <Selector value={h.intCOMDetRequisicionCotizacionLink} vacio={reqIds.length ? 'Seleccione...' : 'Primero seleccione partidas'}
              opciones={cotizaciones.map((c) => ({ value: c.intCOMDetRequisicionCotizacionKey, label: `${c.requisicion} · ${c.proveedor} · $${dinero(c.decImporte)} ${c.moneda}${c.bitSeleccionada ? ' ★' : ''}` }))}
              onChange={(v) => { const c = cotizaciones.find((x) => x.intCOMDetRequisicionCotizacionKey === v); setH((x) => (c ? aplicarCotizacion(x, c) : { ...x, intCOMDetRequisicionCotizacionLink: null })); if (c) elegirProveedor(c.intCOMMastProveedorLink) }} />
          </Campo>
          <Campo etiqueta="Proveedor" requerido className="sm:col-span-2"><Selector catalogo="COM_PROVEEDOR" value={h.intCOMMastProveedorLink} onChange={elegirProveedor} /></Campo>
          <Campo etiqueta="Moneda" requerido><Selector catalogo="GEN_MONEDA" value={h.intGENMonedaLink} onChange={set('intGENMonedaLink')} /></Campo>
          <Campo etiqueta="Condición de pago" requerido><Selector catalogo="GEN_CONDICION_PAGO" value={h.intGENCondicionPagoLink} onChange={set('intGENCondicionPagoLink')} /></Campo>
          <Campo etiqueta="Forma de pago"><Selector catalogo="GEN_FORMA_PAGO" value={h.intGENFormaPagoLink} onChange={set('intGENFormaPagoLink')} /></Campo>
          <Campo etiqueta="Fecha de entrega"><Entrada type="date" value={h.dteFechaEntrega} onChange={set('dteFechaEntrega')} /></Campo>
          <Campo etiqueta="Lugar de entrega" requerido className="sm:col-span-2"><Selector catalogo="GEN_UBICACION" value={h.intGENUbicacionLink} onChange={set('intGENUbicacionLink')} /></Campo>
          <Campo etiqueta="Observaciones" className="sm:col-span-2"><AreaTexto rows={1} value={h.vchObservaciones} onChange={set('vchObservaciones')} /></Campo>
        </div>
      </Tarjeta>

      <Tarjeta titulo="3. Precios e impuestos por partida">
        {!filasSel.length ? <p className="text-sm text-stone-500">Seleccione partidas en el paso 1.</p> : (
          <div className="-m-4 overflow-x-auto">
            <table className="tabla w-full min-w-[1000px] text-sm">
              <thead><tr><th>Req.</th><th>Artículo</th><th className="text-right">Cantidad</th><th className="text-right">Precio unit.</th>
                <th className="text-right">% IVA</th><th className="text-right">% Ret. IVA</th><th className="text-right">% Ret. ISR</th>
                <th className="text-right">Subtotal</th><th className="text-right">Total</th></tr></thead>
              <tbody>
                {filasSel.map((x) => {
                  const k = x.intCOMDetRequisicionKey
                  const p = sel[k]
                  const c = calcular(p)
                  const max = Number(x.decCantidadPendiente) + (extra[k] || 0)
                  const num = (campo, ancho = 'w-20') => <Entrada type="number" min="0" step="any" className={`${ancho} text-right`} value={p[campo]} onChange={(e) => setP(k, campo, e.target.value)} />
                  return (
                    <tr key={k}>
                      <td className="nw">{x.vchFolio}</td><td>{x.articulo}<span className="block text-xs text-stone-500">{x.vchDescripcion}</span></td>
                      <td className="text-right">{num('decCantidad', 'w-24')}<span className={cx('block text-xs', Number(p.decCantidad) > max ? 'text-red-600' : 'text-stone-400')}>máx. {cantidad(max)} {x.unidad}</span></td>
                      <td className="text-right">{num('decPrecioUnitario', 'w-28')}</td>
                      <td className="text-right">{num('decTasaIVA')}</td><td className="text-right">{num('decTasaRetencionIVA')}</td><td className="text-right">{num('decTasaRetencionISR')}</td>
                      <td className="num">{dinero(c.sub)}</td><td className="num font-medium">{dinero(c.total)}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
            <dl className="ml-auto grid max-w-xs grid-cols-2 gap-1 p-4 text-sm">
              <dt className="text-stone-500">Subtotal</dt><dd className="num">{dinero(totales.sub)}</dd>
              <dt className="text-stone-500">IVA</dt><dd className="num">{dinero(totales.iva)}</dd>
              <dt className="text-stone-500">Retenciones</dt><dd className="num">-{dinero(totales.ret)}</dd>
              <dt className="font-semibold">Total</dt><dd className="num font-semibold">{dinero(totales.total)}</dd>
            </dl>
          </div>
        )}
      </Tarjeta>
    </div>
  )
}
