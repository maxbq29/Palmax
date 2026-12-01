import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, Ban, Check, CheckCircle2, Circle, FileDown, PackagePlus, Pencil, Printer, XCircle } from 'lucide-react'
import { api, descargar } from '../../api'
import { Historial } from '../../components/Documento'
import { Boton, Cargando, Dato, DialogoMotivo, Encabezado, Estatus, Tarjeta, cx, useAvisos } from '../../components/ui'
import { cantidad, dinero, fecha, fechaHora } from '../../format'

function PasoAutorizacion({ a }) {
  const clave = a.estatus?.clave
  const Icono = clave === 'AUTORIZADA' ? CheckCircle2 : clave === 'RECHAZADA' ? XCircle : Circle
  return (
    <li className={cx('flex gap-3 rounded-md border p-3', a.esActual ? 'border-amber-300 bg-amber-50' : 'border-stone-200')}>
      <Icono className={cx('mt-0.5 h-5 w-5 shrink-0', clave === 'AUTORIZADA' ? 'text-emerald-600' : clave === 'RECHAZADA' ? 'text-red-600' : 'text-stone-300')} />
      <div className="text-sm">
        <div className="font-medium">{a.nivel}{a.centro && <span className="font-normal text-stone-500"> · {a.centro}</span>}</div>
        {a.autorizo
          ? <div className="text-stone-600">{a.estatus.nombre} por {a.autorizo} · {fechaHora(a.dtmFechaAutoriza)}{a.vchComentario && <span className="block text-xs text-stone-500">“{a.vchComentario}”</span>}</div>
          : <div className="text-stone-500">{a.esActual ? 'En espera de: ' : 'Después: '}{a.posibles.filter(Boolean).join(', ') || 'sin autorizador configurado'}</div>}
      </div>
    </li>
  )
}

export default function OrdenCompraDetalle() {
  const { id } = useParams()
  const navegar = useNavigate()
  const avisar = useAvisos()
  const [o, setO] = useState(null)
  const [dialogo, setDialogo] = useState(null)

  const cargar = useCallback(() => api(`/api/ordenes-compra/${id}`).then(setO).catch((e) => avisar(e.message, 'error')), [id, avisar])
  useEffect(() => { cargar() }, [cargar])
  if (!o) return <Cargando />

  const accion = async (ruta, motivo, mensaje) => {
    try { await api(`/api/ordenes-compra/${id}/${ruta}`, { method: 'POST', body: { motivo } }); avisar(mensaje); setDialogo(null); cargar() } catch (e) { avisar(e.message, 'error') }
  }
  const tiene = (a) => o.acciones.includes(a)
  const esServicio = o.tipo === 'Servicios'
  const tipoEntrada = esServicio ? 'SER' : 'MAT'

  return (
    <div className="space-y-4">
      <Encabezado titulo={<span className="flex items-center gap-3">Orden de compra {o.vchFolio} <Estatus estatus={o.estatus} /></span>} subtitulo={`${o.tipo} · ${o.proveedor}`}>
        <Boton variante="secundario" icono={ArrowLeft} onClick={() => navegar('/compras/ordenes')}>Regresar</Boton>
        <Boton variante="secundario" icono={Printer} onClick={() => window.print()}>Imprimir</Boton>
        {tiene('MODIFICAR') && <Boton variante="secundario" icono={Pencil} onClick={() => navegar(`/compras/ordenes/${id}/editar`)}>Modificar</Boton>}
        {tiene('CANCELAR') && <Boton variante="secundario" icono={Ban} onClick={() => setDialogo('cancelar')}>Cancelar</Boton>}
        {tiene('RECHAZAR') && <Boton variante="peligro" icono={XCircle} onClick={() => setDialogo('rechazar')}>Rechazar</Boton>}
        {tiene('AUTORIZAR') && <Boton variante="exito" icono={Check} onClick={() => setDialogo('autorizar')}>Autorizar</Boton>}
        {tiene('ENTRADA') && <Boton icono={PackagePlus} onClick={() => navegar(`/compras/entradas/${tipoEntrada}/nueva?oc=${id}`)}>Registrar entrada</Boton>}
      </Encabezado>

      <div className="print-area rounded-lg border border-stone-200 bg-white p-5 shadow-sm">
        <div className="mb-4 flex flex-wrap items-start justify-between gap-4 border-b border-stone-200 pb-4">
          <div className="flex items-center gap-3">
            <img src="/palma.svg" alt="" className="h-12 w-12" />
            <div>
              <div className="text-lg font-semibold text-palma-900">{o.empresa.nombre}</div>
              <div className="text-xs text-stone-500">RFC {o.empresa.rfc}</div>
              <div className="text-xs text-stone-500">{o.empresa.direccion}</div>
            </div>
          </div>
          <div className="text-right">
            <div className="text-xs uppercase tracking-wide text-stone-500">Orden de compra</div>
            <div className="text-2xl font-bold text-palma-800">{o.vchFolio}</div>
            <div className="text-sm">Fecha: {fecha(o.dteFecha)}</div>
            <div className="hidden print:block text-sm">Estatus: {o.estatus?.nombre}</div>
          </div>
        </div>
        <div className="mb-4 grid gap-4 sm:grid-cols-2">
          <div className="rounded-md bg-stone-50 p-3 text-sm">
            <div className="mb-1 text-xs font-semibold uppercase text-stone-500">Proveedor</div>
            <div className="font-medium">{o.proveedorDatos.vchRazonSocial}</div>
            <div>RFC: {o.proveedorDatos.vchRFC}</div>
            <div className="text-stone-600">{[o.proveedorDatos.vchDireccion, o.proveedorDatos.vchCiudad, o.proveedorDatos.vchCodigoPostal].filter(Boolean).join(', ')}</div>
            <div className="text-stone-600">{[o.proveedorDatos.vchTelefono, o.proveedorDatos.vchCorreo].filter(Boolean).join(' · ')}</div>
          </div>
          <dl className="grid grid-cols-2 gap-3 text-sm">
            <Dato etiqueta="Moneda">{o.moneda}{o.moneda !== 'MXN' && ` (T.C. ${Number(o.decTipoCambio).toFixed(4)})`}</Dato>
            <Dato etiqueta="Condición de pago">{o.condicionPago}</Dato>
            <Dato etiqueta="Forma de pago">{o.formaPago}</Dato>
            <Dato etiqueta="Fecha de entrega">{fecha(o.dteFechaEntrega)}</Dato>
            <Dato etiqueta="Lugar de entrega">{o.ubicacion}</Dato>
            <Dato etiqueta="Comprador">{o.comprador}</Dato>
          </dl>
        </div>
        <div className="-mx-5 overflow-x-auto">
          <table className="tabla w-full text-sm">
            <thead><tr><th>#</th><th>Código</th><th>Descripción</th><th>Req.</th><th className="text-right">Cantidad</th><th>U.M.</th><th className="text-right">Precio</th>
              <th className="text-right">IVA</th><th className="text-right">Ret.</th><th className="text-right">Importe</th><th className="no-print text-right">Recibido</th></tr></thead>
            <tbody>
              {o.partidas.map((p) => (
                <tr key={p.intCOMDetOrdenCompraKey}>
                  <td>{p.intPartida}</td><td className="nw">{p.codigo}</td>
                  <td>{p.vchDescripcion}<span className="block text-xs text-stone-500">{p.centro} · {p.cuenta}</span></td>
                  <td className="nw">{p.requisicion}</td><td className="num">{cantidad(p.decCantidad)}</td><td>{p.unidad}</td><td className="num">{dinero(p.decPrecioUnitario)}</td>
                  <td className="num">{dinero(p.decIVA)}<span className="block text-xs text-stone-400">{Number(p.decTasaIVA)}%</span></td>
                  <td className="num">{dinero(Number(p.decRetencionIVA) + Number(p.decRetencionISR))}</td>
                  <td className="num">{dinero(p.decSubtotal)}</td>
                  <td className="no-print num">{esServicio ? `${Number(p.decPorcentajeRecibido)}%` : cantidad(p.decCantidadRecibida)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="mt-4 flex flex-wrap justify-between gap-4">
          <div className="max-w-md text-sm text-stone-600">{o.vchObservaciones && <><b>Observaciones:</b> {o.vchObservaciones}</>}</div>
          <dl className="grid w-64 grid-cols-2 gap-1 text-sm">
            <dt className="text-stone-500">Subtotal</dt><dd className="num">{dinero(o.decSubtotal)}</dd>
            <dt className="text-stone-500">IVA</dt><dd className="num">{dinero(o.decIVA)}</dd>
            {Number(o.decRetencionIVA) > 0 && <><dt className="text-stone-500">Ret. IVA</dt><dd className="num">-{dinero(o.decRetencionIVA)}</dd></>}
            {Number(o.decRetencionISR) > 0 && <><dt className="text-stone-500">Ret. ISR</dt><dd className="num">-{dinero(o.decRetencionISR)}</dd></>}
            <dt className="border-t pt-1 font-semibold">Total {o.moneda}</dt><dd className="num border-t pt-1 font-semibold">{dinero(o.decTotal)}</dd>
            {o.moneda !== 'MXN' && <><dt className="text-xs text-stone-500">Equivalente MXN</dt><dd className="num text-xs text-stone-500">{dinero(o.decTotalMonedaBase)}</dd></>}
          </dl>
        </div>
        <div className="mt-10 hidden grid-cols-3 gap-8 text-center text-xs print:grid">
          {o.autorizaciones.map((a) => <div key={a.intCOMDetOrdenCompraAutorizacionKey} className="border-t border-stone-400 pt-1">{a.autorizo || ' '}<br />{a.nivel}</div>)}
        </div>
      </div>

      <div className="no-print grid gap-4 lg:grid-cols-2">
        <Tarjeta titulo="Autorizaciones">
          {!o.autorizaciones.length ? <p className="text-sm text-stone-500">No requirió autorización.</p> : <ol className="space-y-2">{o.autorizaciones.map((a) => <PasoAutorizacion key={a.intCOMDetOrdenCompraAutorizacionKey} a={a} />)}</ol>}
          {o.vchMotivoRechazo && <p className="mt-2 text-sm text-red-700">Motivo de rechazo: {o.vchMotivoRechazo}</p>}
          {o.vchMotivoCancelacion && <p className="mt-2 text-sm text-stone-600">Motivo de cancelación: {o.vchMotivoCancelacion}</p>}
        </Tarjeta>
        <div className="space-y-4">
          {o.cotizacion && (
            <Tarjeta titulo="Cotización seleccionada">
              <div className="flex flex-wrap items-center justify-between gap-2 text-sm">
                <span>{o.cotizacion.proveedor} · {o.cotizacion.requisicion} · <b>${dinero(o.cotizacion.decImporte)}</b></span>
                {o.cotizacion.tieneArchivo && <Boton variante="secundario" icono={FileDown} onClick={() => descargar(`/api/requisiciones/${o.cotizacion.intCOMMastRequisicionLink}/cotizaciones/${o.cotizacion.intCOMDetRequisicionCotizacionKey}/archivo`, o.cotizacion.vchArchivoNombre)}>{o.cotizacion.vchArchivoNombre}</Boton>}
              </div>
            </Tarjeta>
          )}
          <Tarjeta titulo="Entradas">
            {!o.entradas.length ? <p className="text-sm text-stone-500">Sin entradas registradas.</p> : (
              <ul className="divide-y divide-stone-100 text-sm">
                {o.entradas.map((e) => (
                  <li key={e.intCOMMastEntradaKey} className="flex items-center justify-between py-1.5">
                    <Link className="font-medium text-palma-700 hover:underline" to={`/compras/entradas/${tipoEntrada}/${e.intCOMMastEntradaKey}`}>{e.vchFolio}</Link>
                    <span>{fecha(e.dteFecha)}</span><span className="tabular-nums">{dinero(e.decSubtotal)}</span><Estatus estatus={e.estatus} />
                  </li>
                ))}
              </ul>
            )}
          </Tarjeta>
        </div>
      </div>
      <Historial filas={o.historial} />
      <DialogoMotivo abierto={dialogo === 'autorizar'} titulo={`Autorizar ${o.vchFolio}`} etiqueta="Comentario" requerido={false} variante="exito" textoBoton="Autorizar"
        onCerrar={() => setDialogo(null)} onAceptar={(m) => accion('autorizar', m, 'Autorización registrada')} />
      <DialogoMotivo abierto={dialogo === 'rechazar'} titulo={`Rechazar ${o.vchFolio}`} variante="peligro" textoBoton="Rechazar"
        onCerrar={() => setDialogo(null)} onAceptar={(m) => accion('rechazar', m, 'Orden de compra rechazada')} />
      <DialogoMotivo abierto={dialogo === 'cancelar'} titulo={`Cancelar ${o.vchFolio}`} variante="peligro" textoBoton="Cancelar orden"
        onCerrar={() => setDialogo(null)} onAceptar={(m) => accion('cancelar', m, 'Orden de compra cancelada')} />
    </div>
  )
}
