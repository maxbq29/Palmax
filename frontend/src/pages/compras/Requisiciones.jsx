import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Plus } from 'lucide-react'
import { api, qs } from '../../api'
import { useAuth } from '../../auth'
import { ESTATUS_DOC, FiltroEstatus } from '../../components/Documento'
import Tabla from '../../components/Tabla'
import { Boton, Encabezado, Estatus, useAvisos } from '../../components/ui'
import { dinero, fecha } from '../../format'

export default function Requisiciones() {
  const { puede } = useAuth()
  const navegar = useNavigate()
  const avisar = useAvisos()
  const [estatus, setEstatus] = useState('')
  const [filas, setFilas] = useState([])
  const [cargando, setCargando] = useState(true)

  useEffect(() => {
    setCargando(true)
    api('/api/requisiciones' + qs({ estatus })).then(setFilas).catch((e) => avisar(e.message, 'error')).finally(() => setCargando(false))
  }, [estatus, avisar])

  return (
    <div>
      <Encabezado titulo="Requisiciones" subtitulo="Solicitudes de compra de materiales y servicios">
        {puede('COM_REQUISICION', 'ALTA') && <Boton icono={Plus} onClick={() => navegar('/compras/requisiciones/nueva')}>Nueva requisición</Boton>}
      </Encabezado>
      <div className="mb-3"><FiltroEstatus opciones={ESTATUS_DOC} valor={estatus} onChange={setEstatus} /></div>
      <Tabla filas={filas} cargando={cargando} exportar={puede('COM_REQUISICION', 'EXPORTAR')} nombre="Requisiciones"
        onFila={(f) => navegar(`/compras/requisiciones/${f.intCOMMastRequisicionKey}`)}
        columnas={[
          { clave: 'vchFolio', titulo: 'Folio', render: (f) => <b className="text-palma-700">{f.vchFolio}</b>, valor: (f) => f.vchFolio },
          { clave: 'dteFecha', titulo: 'Fecha', valor: (f) => fecha(f.dteFecha) },
          { clave: 'tipo', titulo: 'Tipo' }, { clave: 'centro', titulo: 'Centro de costos' }, { clave: 'solicitante', titulo: 'Solicitante' },
          { clave: 'prioridad', titulo: 'Prioridad' },
          { clave: 'dteFechaRequerida', titulo: 'Requerida', valor: (f) => fecha(f.dteFechaRequerida) },
          { clave: 'decTotal', titulo: 'Total estimado', num: true, valor: (f) => `${dinero(f.decTotal)} ${f.moneda}` },
          { clave: 'estatus', titulo: 'Estatus', render: (f) => <Estatus estatus={f.estatus} />, valor: (f) => f.estatus?.nombre },
        ]} />
    </div>
  )
}
