import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Plus } from 'lucide-react'
import { api } from '../../api'
import { useAuth } from '../../auth'
import Tabla from '../../components/Tabla'
import { Boton, Encabezado, Estatus, useAvisos } from '../../components/ui'
import { dinero, fecha } from '../../format'

export const VENTANA_ENTRADA = { MAT: 'COM_ENTRADA_ALMACEN', SER: 'COM_ENTRADA_SERVICIO' }
export const TITULO_ENTRADA = { MAT: 'Entradas de almacén', SER: 'Entradas de servicio' }

export default function Entradas() {
  const { tipo } = useParams()
  const { puede } = useAuth()
  const navegar = useNavigate()
  const avisar = useAvisos()
  const [filas, setFilas] = useState([])
  const [cargando, setCargando] = useState(true)
  const v = VENTANA_ENTRADA[tipo]

  useEffect(() => {
    setCargando(true)
    api(`/api/entradas?tipo=${tipo}`).then(setFilas).catch((e) => avisar(e.message, 'error')).finally(() => setCargando(false))
  }, [tipo, avisar])

  return (
    <div>
      <Encabezado titulo={TITULO_ENTRADA[tipo]} subtitulo={tipo === 'MAT' ? 'Recepción de materiales en almacén (inventario PEPS)' : 'Recepción de servicios por porcentaje de avance'}>
        {puede(v, 'ALTA') && <Boton icono={Plus} onClick={() => navegar(`/compras/entradas/${tipo}/nueva`)}>Nueva entrada</Boton>}
      </Encabezado>
      <Tabla filas={filas} cargando={cargando} exportar={puede(v, 'EXPORTAR')} nombre={TITULO_ENTRADA[tipo]}
        onFila={(f) => navegar(`/compras/entradas/${tipo}/${f.intCOMMastEntradaKey}`)}
        columnas={[
          { clave: 'vchFolio', titulo: 'Folio', render: (f) => <b className="text-palma-700">{f.vchFolio}</b>, valor: (f) => f.vchFolio },
          { clave: 'dteFecha', titulo: 'Fecha', valor: (f) => fecha(f.dteFecha) },
          { clave: 'ordenCompra', titulo: 'Orden de compra' }, { clave: 'proveedor', titulo: 'Proveedor' },
          ...(tipo === 'MAT' ? [{ clave: 'almacen', titulo: 'Almacén' }] : []),
          { clave: 'vchFactura', titulo: 'Factura' },
          { clave: 'decSubtotal', titulo: 'Subtotal', num: true, valor: (f) => `${dinero(f.decSubtotal)} ${f.moneda}` },
          { clave: 'estatus', titulo: 'Estatus', render: (f) => <Estatus estatus={f.estatus} />, valor: (f) => f.estatus?.nombre },
        ]} />
    </div>
  )
}
