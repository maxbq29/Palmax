import { useEffect, useMemo, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Plus, Save, X } from 'lucide-react'
import { api } from '../../api'
import { AreaTexto, Boton, Campo, Cargando, Encabezado, Entrada, Selector, Tarjeta, useAvisos, useOpciones } from '../../components/ui'
import { dinero, hoy, redondear } from '../../format'

const partidaVacia = () => ({ intINVMaterialLink: null, intCOMServicioLink: null, vchDescripcion: '', intPTOCuentaContableLink: null, decCantidad: '', decPrecioEstimado: '' })

export default function RequisicionForm() {
  const { id } = useParams()
  const navegar = useNavigate()
  const avisar = useAvisos()
  const tipos = useOpciones('COM_TIPO_COMPRA')
  const [asig, setAsig] = useState(null)
  const [r, setR] = useState(null)
  const [guardando, setGuardando] = useState(false)

  useEffect(() => {
    api('/api/requisiciones/asignaciones').then(setAsig).catch((e) => avisar(e.message, 'error'))
    if (id) {
      api(`/api/requisiciones/${id}`).then((d) => setR({
        ...d,
        partidas: d.partidas.map((p) => ({ ...p, decCantidad: Number(p.decCantidad), decPrecioEstimado: Number(p.decPrecioEstimado) })),
      })).catch((e) => avisar(e.message, 'error'))
    } else {
      setR({ dteFecha: hoy(), dteFechaRequerida: '', intCOMTipoCompraLink: null, intCOMPrioridadLink: null, intPTOCentroCostoLink: null,
        intGENUbicacionLink: null, intGENMonedaLink: null, vchJustificacion: '', partidas: [partidaVacia()] })
    }
  }, [id, avisar])

  const esServicio = useMemo(() => tipos.find((t) => t.value === r?.intCOMTipoCompraLink)?.label.startsWith('SER'), [tipos, r?.intCOMTipoCompraLink])
  const articulos = esServicio ? asig?.servicios : asig?.materiales
  const total = (r?.partidas || []).reduce((s, p) => s + redondear((Number(p.decCantidad) || 0) * (Number(p.decPrecioEstimado) || 0)), 0)

  if (!r || !asig) return <Cargando />
  const set = (k) => (v) => setR((x) => ({ ...x, [k]: v?.target ? v.target.value : v }))
  const setP = (i, cambios) => setR((x) => ({ ...x, partidas: x.partidas.map((p, j) => (j === i ? { ...p, ...cambios } : p)) }))
  const elegirArticulo = (i, valor) => {
    const art = articulos.find((a) => a.value === valor)
    const cuentaValida = art && asig.cuentas.some((c) => c.value === art.cuenta)
    setP(i, {
      [esServicio ? 'intCOMServicioLink' : 'intINVMaterialLink']: valor,
      ...(cuentaValida && !r.partidas[i].intPTOCuentaContableLink ? { intPTOCuentaContableLink: art.cuenta } : {}),
    })
  }
  const guardar = async () => {
    setGuardando(true)
    try {
      const cuerpo = {
        ...r,
        dteFechaRequerida: r.dteFechaRequerida || null,
        partidas: r.partidas.map((p) => ({
          intINVMaterialLink: esServicio ? null : p.intINVMaterialLink, intCOMServicioLink: esServicio ? p.intCOMServicioLink : null,
          vchDescripcion: p.vchDescripcion, intPTOCuentaContableLink: p.intPTOCuentaContableLink,
          decCantidad: Number(p.decCantidad) || 0, decPrecioEstimado: Number(p.decPrecioEstimado) || 0,
        })),
      }
      const res = await api(`/api/requisiciones${id ? '/' + id : ''}`, { method: id ? 'PUT' : 'POST', body: cuerpo })
      avisar(`Requisición ${res.folio} guardada`)
      res.advertencias?.forEach((a) => avisar(a, 'aviso'))
      navegar(`/compras/requisiciones/${res.id}`)
    } catch (e) { avisar(e.message, 'error') } finally { setGuardando(false) }
  }

  return (
    <div className="space-y-4">
      <Encabezado titulo={id ? `Modificar requisición ${r.vchFolio}` : 'Nueva requisición'} subtitulo="Las cotizaciones se agregan después de guardar">
        <Boton variante="secundario" onClick={() => navegar(-1)}>Cancelar</Boton>
        <Boton icono={Save} cargando={guardando} onClick={guardar}>Guardar</Boton>
      </Encabezado>
      <Tarjeta titulo="Datos generales">
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Campo etiqueta="Tipo de compra" requerido>
            <Selector opciones={tipos} value={r.intCOMTipoCompraLink}
              onChange={(v) => setR((x) => ({ ...x, intCOMTipoCompraLink: v, partidas: [partidaVacia()] }))} />
          </Campo>
          <Campo etiqueta="Centro de costos" requerido><Selector opciones={asig.centros} value={r.intPTOCentroCostoLink} onChange={set('intPTOCentroCostoLink')} /></Campo>
          <Campo etiqueta="Prioridad" requerido><Selector catalogo="COM_PRIORIDAD" value={r.intCOMPrioridadLink} onChange={set('intCOMPrioridadLink')} /></Campo>
          <Campo etiqueta="Moneda" requerido><Selector catalogo="GEN_MONEDA" value={r.intGENMonedaLink} onChange={set('intGENMonedaLink')} /></Campo>
          <Campo etiqueta="Lugar de entrega" requerido><Selector catalogo="GEN_UBICACION" value={r.intGENUbicacionLink} onChange={set('intGENUbicacionLink')} /></Campo>
          <Campo etiqueta="Fecha"><Entrada type="date" value={r.dteFecha} disabled /></Campo>
          <Campo etiqueta="Fecha requerida"><Entrada type="date" value={r.dteFechaRequerida || ''} onChange={set('dteFechaRequerida')} /></Campo>
          <Campo etiqueta="Justificación" className="sm:col-span-2 lg:col-span-4"><AreaTexto rows={2} value={r.vchJustificacion} onChange={set('vchJustificacion')} /></Campo>
        </div>
      </Tarjeta>
      <Tarjeta titulo="Partidas" acciones={<span className="text-sm">Total estimado: <b className="tabular-nums">${dinero(total)}</b></span>}>
        {!r.intCOMTipoCompraLink ? <p className="text-sm text-stone-500">Seleccione el tipo de compra para capturar partidas.</p> : (
          <div className="-mx-4 overflow-x-auto">
            <table className="tabla w-full min-w-[900px] text-sm">
              <thead><tr><th>#</th><th>{esServicio ? 'Servicio' : 'Material'}</th><th>Descripción / especificación</th><th>Cuenta contable</th>
                <th className="text-right">Cantidad</th><th>U.M.</th><th className="text-right">Precio est.</th><th className="text-right">Importe</th><th /></tr></thead>
              <tbody>
                {r.partidas.map((p, i) => {
                  const art = articulos.find((a) => a.value === (esServicio ? p.intCOMServicioLink : p.intINVMaterialLink))
                  return (
                    <tr key={i}>
                      <td className="text-stone-400">{i + 1}</td>
                      <td className="min-w-56"><Selector opciones={articulos} value={esServicio ? p.intCOMServicioLink : p.intINVMaterialLink} onChange={(v) => elegirArticulo(i, v)} /></td>
                      <td className="min-w-48"><Entrada value={p.vchDescripcion} onChange={(e) => setP(i, { vchDescripcion: e.target.value })} placeholder="Opcional" /></td>
                      <td className="min-w-48"><Selector opciones={asig.cuentas} value={p.intPTOCuentaContableLink} onChange={(v) => setP(i, { intPTOCuentaContableLink: v })} /></td>
                      <td className="w-28"><Entrada type="number" min="0" step="any" className="text-right" value={p.decCantidad} onChange={(e) => setP(i, { decCantidad: e.target.value })} /></td>
                      <td className="text-stone-500">{art?.unidad}</td>
                      <td className="w-32"><Entrada type="number" min="0" step="any" className="text-right" value={p.decPrecioEstimado} onChange={(e) => setP(i, { decPrecioEstimado: e.target.value })} /></td>
                      <td className="num">{dinero((Number(p.decCantidad) || 0) * (Number(p.decPrecioEstimado) || 0))}</td>
                      <td><Boton variante="fantasma" icono={X} disabled={r.partidas.length === 1} onClick={() => setR((x) => ({ ...x, partidas: x.partidas.filter((_, j) => j !== i) }))} /></td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
            <div className="px-4 pt-3"><Boton variante="secundario" icono={Plus} onClick={() => setR((x) => ({ ...x, partidas: [...x.partidas, partidaVacia()] }))}>Agregar partida</Boton></div>
          </div>
        )}
      </Tarjeta>
    </div>
  )
}
