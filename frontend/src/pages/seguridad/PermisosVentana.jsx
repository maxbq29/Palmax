import { useEffect, useState } from 'react'
import { Save } from 'lucide-react'
import { api } from '../../api'
import { useAuth } from '../../auth'
import { Boton, Cargando, Encabezado, useAvisos } from '../../components/ui'

export default function PermisosVentana() {
  const { puede } = useAuth()
  const avisar = useAvisos()
  const [datos, setDatos] = useState(null)
  const [asignados, setAsignados] = useState({})
  const editable = puede('SEG_VENTANA_PERMISO', 'MODIFICAR')

  useEffect(() => {
    api('/api/seguridad/ventanas-permisos').then((d) => {
      setDatos(d)
      setAsignados(Object.fromEntries(d.ventanas.map((v) => [v.id, v.asignados])))
    }).catch((e) => avisar(e.message, 'error'))
  }, [avisar])

  if (!datos) return <Cargando />
  const toggle = (vid, pid) => setAsignados((o) => ({ ...o, [vid]: o[vid].includes(pid) ? o[vid].filter((x) => x !== pid) : [...o[vid], pid] }))
  const guardar = async () => {
    if (!window.confirm('Quitar un permiso de una ventana también lo quita de todos los perfiles. ¿Continuar?')) return
    try { await api('/api/seguridad/ventanas-permisos', { method: 'PUT', body: asignados }); avisar('Configuración guardada') } catch (e) { avisar(e.message, 'error') }
  }
  return (
    <div>
      <Encabezado titulo="Permisos por ventana" subtitulo="Defina qué permisos (estándar y especiales) aplican a cada ventana">
        {editable && <Boton icono={Save} onClick={guardar}>Guardar</Boton>}
      </Encabezado>
      <div className="overflow-x-auto rounded-lg border border-stone-200 bg-white shadow-sm">
        <table className="tabla w-full text-sm">
          <thead><tr><th>Módulo</th><th>Ventana</th>{datos.permisos.map((p) => <th key={p.intSEGPermisoKey} className="text-center">{p.vchNombre}{p.bitEspecial && <span className="text-amber-600"> *</span>}</th>)}</tr></thead>
          <tbody>
            {datos.ventanas.map((v) => (
              <tr key={v.id}>
                <td className="text-stone-500">{v.modulo}</td><td>{v.nombre}</td>
                {datos.permisos.map((p) => (
                  <td key={p.intSEGPermisoKey} className="text-center">
                    <input type="checkbox" className="h-4 w-4 accent-palma-700" disabled={!editable} checked={asignados[v.id]?.includes(p.intSEGPermisoKey)} onChange={() => toggle(v.id, p.intSEGPermisoKey)} />
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="mt-2 text-xs text-stone-500">* Permiso especial</p>
    </div>
  )
}
