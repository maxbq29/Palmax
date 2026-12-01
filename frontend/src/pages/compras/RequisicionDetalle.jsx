import { useCallback, useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, Ban, Check, FileDown, Pencil, Plus, Star, Trash2, XCircle } from 'lucide-react'
import { api, descargar } from '../../api'
import { useAuth } from '../../auth'
import { Historial } from '../../components/Documento'
import { AreaTexto, Boton, Campo, Cargando, Dato, DialogoMotivo, Encabezado, Entrada, Estatus, Modal, Selector, Tarjeta, cx, useAvisos } from '../../components/ui'
import { cantidad, dinero, fecha, fechaHora, hoy } from '../../format'

function NuevaCotizacion({ abierto, req, onCerrar, onListo }) {
  const avisar = useAvisos()
  const [c, setC] = useState({})
  const [archivo, setArchivo] = useState(null)
  const [enviando, setEnviando] = useState(false)
  useEffect(() => { if (abierto) { setC({ dteFecha: hoy(), intGENMonedaLink: req.intGENMonedaLink }); setArchivo(null) } }, [abierto, req.intGENMonedaLink])
  const guardar = async () => {
    const form = new FormData()
    Object.entries(c).forEach(([k, v]) => v !== null && v !== undefined && v !== '' && form.append(k, v))
    if (archivo) form.append('archivo', archivo)
    setEnviando(true)
    try {
      await api(`/api/requisiciones/${req.intCOMMastRequisicionKey}/cotizaciones`, { method: 'POST', form })
      avisar('Cotización agregada'); onListo()
    } catch (e) { avisar(e.message, 'error') } finally { setEnviando(false) }
  }
  const set = (k) => (v) => setC((x) => ({ ...x, [k]: v?.target ? v.target.value : v }))
  return (
    <Modal abierto={abierto} titulo="Agregar cotización" onCerrar={onCerrar}
      pie={<><Boton variante="secundario" onClick={onCerrar}>Cancelar</Boton><Boton cargando={enviando} onClick={guardar}>Guardar</Boton></>}>
      <div className="grid gap-3 sm:grid-cols-2">
        <Campo etiqueta="Proveedor" requerido className="sm:col-span-2"><Selector catalogo="COM_PROVEEDOR" value={c.intCOMMastProveedorLink} onChange={set('intCOMMastProveedorLink')} /></Campo>
        <Campo etiqueta="Fecha" requerido><Entrada type="date" value={c.dteFecha} onChange={set('dteFecha')} /></Campo>
        <Campo etiqueta="Moneda" requerido><Selector catalogo="GEN_MONEDA" value={c.intGENMonedaLink} onChange={set('intGENMonedaLink')} /></Campo>
        <Campo etiqueta="Importe total" requerido><Entrada type="number" step="any" min="0" value={c.decImporte} onChange={set('decImporte')} /></Campo>
        <Campo etiqueta="Días de entrega"><Entrada type="number" min="0" value={c.intDiasEntrega} onChange={set('intDiasEntrega')} /></Campo>
        <Campo etiqueta="Condiciones" className="sm:col-span-2"><AreaTexto rows={2} value={c.vchCondiciones} onChange={set('vchCondiciones')} /></Campo>
        <Campo etiqueta="Archivo de la cotización (PDF, imagen...)" className="sm:col-span-2">
          <input type="file" className="block w-full text-sm file:mr-3 file:rounded-md file:border-0 file:bg-palma-50 file:px-3 file:py-1.5 file:text-palma-700"
            onChange={(e) => setArchivo(e.target.files[0] || null)} />
        </Campo>
      </div>
    </Modal>
  )
}

export default function RequisicionDetalle() {
  const { id } = useParams()
  const navegar = useNavigate()
  const avisar = useAvisos()
  const { puede } = useAuth()
  const [r, setR] = useState(null)
  const [dialogo, setDialogo] = useState(null)
  const [nuevaCot, setNuevaCot] = useState(false)

  const cargar = useCallback(() => api(`/api/requisiciones/${id}`).then(setR).catch((e) => avisar(e.message, 'error')), [id, avisar])
  useEffect(() => { cargar() }, [cargar])
  if (!r) return <Cargando />

  const accion = async (ruta, cuerpo, mensaje) => {
    try { await api(`/api/requisiciones/${id}/${ruta}`, { method: 'POST', body: cuerpo }); avisar(mensaje); setDialogo(null); cargar() } catch (e) { avisar(e.message, 'error') }
  }
  const quitarCot = async (c) => {
    if (!window.confirm('¿Eliminar la cotización?')) return
    try { await api(`/api/requisiciones/${id}/cotizaciones/${c.intCOMDetRequisicionCotizacionKey}`, { method: 'DELETE' }); cargar() } catch (e) { avisar(e.message, 'error') }
  }
  const tiene = (a) => r.acciones.includes(a)
  const faltan = Math.max(0, r.cotizacionesMinimas - r.cotizaciones.length)

  return (
    <div className="space-y-4">
      <Encabezado titulo={<span className="flex items-center gap-3">Requisición {r.vchFolio} <Estatus estatus={r.estatus} /></span>} subtitulo={`${r.tipo} · ${r.centro}`}>
        <Boton variante="secundario" icono={ArrowLeft} onClick={() => navegar('/compras/requisiciones')}>Regresar</Boton>
        {tiene('MODIFICAR') && <Boton variante="secundario" icono={Pencil} onClick={() => navegar(`/compras/requisiciones/${id}/editar`)}>Modificar</Boton>}
        {tiene('CANCELAR') && <Boton variante="secundario" icono={Ban} onClick={() => setDialogo('cancelar')}>Cancelar</Boton>}
        {tiene('RECHAZAR') && <Boton variante="peligro" icono={XCircle} onClick={() => setDialogo('rechazar')}>Rechazar</Boton>}
        {tiene('AUTORIZAR') && <Boton variante="exito" icono={Check} onClick={() => setDialogo('autorizar')}>Autorizar</Boton>}
      </Encabezado>

      <Tarjeta>
        <dl className="grid gap-4 sm:grid-cols-3 lg:grid-cols-6">
          <Dato etiqueta="Fecha">{fecha(r.dteFecha)}</Dato>
          <Dato etiqueta="Fecha requerida">{fecha(r.dteFechaRequerida)}</Dato>
          <Dato etiqueta="Solicitante">{r.solicitante}</Dato>
          <Dato etiqueta="Prioridad">{r.prioridad}</Dato>
          <Dato etiqueta="Lugar de entrega">{r.ubicacion}</Dato>
          <Dato etiqueta="Total estimado">${dinero(r.decTotal)} {r.moneda}{r.moneda !== 'MXN' && <span className="block text-xs text-stone-500">T.C. {Number(r.decTipoCambio).toFixed(4)}</span>}</Dato>
          {r.autoriza && <Dato etiqueta={r.estatus.clave === 'RECHAZADA' ? 'Rechazó' : 'Autorizó'}>{r.autoriza} <span className="block text-xs text-stone-500">{fechaHora(r.dtmFechaAutoriza)}</span></Dato>}
          {r.vchMotivoRechazo && <Dato etiqueta="Motivo de rechazo">{r.vchMotivoRechazo}</Dato>}
          {r.vchJustificacion && <div className="sm:col-span-3 lg:col-span-4"><Dato etiqueta="Justificación">{r.vchJustificacion}</Dato></div>}
        </dl>
      </Tarjeta>

      <Tarjeta titulo="Partidas">
        <div className="-m-4 overflow-x-auto">
          <table className="tabla w-full text-sm">
            <thead><tr><th>#</th><th>Artículo</th><th>Descripción</th><th>Cuenta</th><th className="text-right">Cantidad</th><th>U.M.</th>
              <th className="text-right">Precio est.</th><th className="text-right">Importe</th><th className="text-right">Ordenado</th></tr></thead>
            <tbody>
              {r.partidas.map((p) => (
                <tr key={p.intCOMDetRequisicionKey}>
                  <td>{p.intPartida}</td><td>{p.articulo}</td><td>{p.vchDescripcion}</td><td className="text-stone-500">{p.cuenta}</td>
                  <td className="num">{cantidad(p.decCantidad)}</td><td>{p.unidad}</td><td className="num">{dinero(p.decPrecioEstimado)}</td>
                  <td className="num">{dinero(p.decImporte)}</td>
                  <td className={cx('num', Number(p.decCantidadOrdenada) >= Number(p.decCantidad) ? 'text-emerald-700' : Number(p.decCantidadOrdenada) > 0 && 'text-indigo-700')}>{cantidad(p.decCantidadOrdenada)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Tarjeta>

      <Tarjeta titulo={`Cotizaciones (${r.cotizaciones.length} de ${r.cotizacionesMinimas} requeridas)`}
        acciones={tiene('COTIZACIONES') && <Boton variante="secundario" icono={Plus} onClick={() => setNuevaCot(true)}>Agregar cotización</Boton>}>
        {faltan > 0 && r.estatus.clave === 'PENDIENTE' && <p className="mb-3 rounded-md bg-amber-50 px-3 py-2 text-sm text-amber-800">Faltan {faltan} cotización(es) para poder autorizar la requisición.</p>}
        <div className="grid gap-3 md:grid-cols-3">
          {r.cotizaciones.map((c) => (
            <div key={c.intCOMDetRequisicionCotizacionKey} className={cx('rounded-lg border p-3 text-sm', c.bitSeleccionada ? 'border-amber-400 bg-amber-50' : 'border-stone-200')}>
              <div className="mb-1 flex items-start justify-between gap-2">
                <b>{c.proveedor}</b>
                {c.bitSeleccionada && <span className="flex items-center gap-1 text-xs font-medium text-amber-700"><Star className="h-3.5 w-3.5 fill-amber-400" />Seleccionada</span>}
              </div>
              <div className="text-lg font-semibold tabular-nums">${dinero(c.decImporte)} <span className="text-xs font-normal text-stone-500">{c.moneda}</span></div>
              <div className="text-xs text-stone-500">{fecha(c.dteFecha)}{c.intDiasEntrega != null && ` · ${c.intDiasEntrega} días de entrega`}</div>
              {c.vchCondiciones && <p className="mt-1 text-xs">{c.vchCondiciones}</p>}
              <div className="mt-2 flex flex-wrap gap-1">
                {c.tieneArchivo && <Boton variante="secundario" icono={FileDown} className="px-2 py-1 text-xs" onClick={() => descargar(`/api/requisiciones/${id}/cotizaciones/${c.intCOMDetRequisicionCotizacionKey}/archivo`, c.vchArchivoNombre)}>{c.vchArchivoNombre}</Boton>}
                {tiene('SELECCIONAR_COTIZACION') && !c.bitSeleccionada && <Boton variante="fantasma" icono={Star} className="px-2 py-1 text-xs" onClick={() => accion(`cotizaciones/${c.intCOMDetRequisicionCotizacionKey}/seleccionar`, {}, 'Cotización seleccionada')}>Seleccionar</Boton>}
                {tiene('COTIZACIONES') && <Boton variante="fantasma" icono={Trash2} className="px-2 py-1 text-xs" onClick={() => quitarCot(c)} />}
              </div>
            </div>
          ))}
        </div>
      </Tarjeta>

      <Historial filas={r.historial} />
      <NuevaCotizacion abierto={nuevaCot} req={r} onCerrar={() => setNuevaCot(false)} onListo={() => { setNuevaCot(false); cargar() }} />
      <DialogoMotivo abierto={dialogo === 'autorizar'} titulo="Autorizar requisición" etiqueta="Comentario" requerido={false} variante="exito" textoBoton="Autorizar"
        onCerrar={() => setDialogo(null)} onAceptar={(m) => accion('autorizar', { motivo: m }, 'Requisición autorizada')} />
      <DialogoMotivo abierto={dialogo === 'rechazar'} titulo="Rechazar requisición" variante="peligro" textoBoton="Rechazar"
        onCerrar={() => setDialogo(null)} onAceptar={(m) => accion('rechazar', { motivo: m }, 'Requisición rechazada')} />
      <DialogoMotivo abierto={dialogo === 'cancelar'} titulo="Cancelar requisición" variante="peligro" textoBoton="Cancelar requisición"
        onCerrar={() => setDialogo(null)} onAceptar={(m) => accion('cancelar', { motivo: m }, 'Requisición cancelada')} />
      {puede('COM_ORDEN_COMPRA', 'ALTA') && ['AUTORIZADA', 'PARCIAL'].includes(r.estatus.clave) && (
        <div className="no-print"><Boton icono={Plus} onClick={() => navegar(`/compras/ordenes/nueva?requisicion=${id}`)}>Generar orden de compra</Boton></div>
      )}
    </div>
  )
}
