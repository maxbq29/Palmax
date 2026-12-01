import { useEffect, useMemo, useState } from 'react'
import { Save } from 'lucide-react'
import { api } from '../../api'
import { useAuth } from '../../auth'
import { Boton, Campo, Cargando, Encabezado, Selector, Tarjeta, useAvisos } from '../../components/ui'

export default function PermisosPerfil() {
  const { puede, recargar } = useAuth()
  const avisar = useAvisos()
  const [perfil, setPerfil] = useState(null)
  const [datos, setDatos] = useState(null)
  const [otorgados, setOtorgados] = useState({})
  const [cargando, setCargando] = useState(false)
  const editable = puede('SEG_PERFIL_PERMISO', 'MODIFICAR')

  useEffect(() => {
    if (!perfil) return
    setCargando(true)
    api(`/api/seguridad/perfiles/${perfil}/permisos`).then((d) => {
      setDatos(d)
      setOtorgados(Object.fromEntries(d.ventanas.map((v) => [v.id, v.otorgados])))
    }).catch((e) => avisar(e.message, 'error')).finally(() => setCargando(false))
  }, [perfil, avisar])

  const modulos = useMemo(() => {
    const g = {}
    datos?.ventanas.forEach((v) => { (g[v.modulo] = g[v.modulo] || []).push(v) })
    return g
  }, [datos])

  const toggle = (vid, pid) => setOtorgados((o) => ({ ...o, [vid]: o[vid].includes(pid) ? o[vid].filter((x) => x !== pid) : [...o[vid], pid] }))
  const todaFila = (v) => setOtorgados((o) => ({ ...o, [v.id]: o[v.id].length === v.disponibles.length ? [] : [...v.disponibles] }))
  const guardar = async () => {
    try { await api(`/api/seguridad/perfiles/${perfil}/permisos`, { method: 'PUT', body: otorgados }); avisar('Permisos guardados'); recargar() } catch (e) { avisar(e.message, 'error') }
  }

  return (
    <div>
      <Encabezado titulo="Permisos por perfil" subtitulo="Asigne a cada perfil los permisos por ventana (alta, baja, modificación y permisos especiales)">
        {editable && perfil && <Boton icono={Save} onClick={guardar}>Guardar</Boton>}
      </Encabezado>
      <Campo etiqueta="Perfil" className="mb-4 max-w-sm"><Selector catalogo="SEG_PERFIL" value={perfil} onChange={setPerfil} /></Campo>
      {cargando ? <Cargando /> : datos && (
        <div className="space-y-4">
          {Object.entries(modulos).map(([modulo, ventanas]) => (
            <Tarjeta key={modulo} titulo={modulo}>
              <div className="-m-4 overflow-x-auto">
                <table className="tabla w-full text-sm">
                  <thead><tr><th>Ventana</th>{datos.permisos.map((p) => <th key={p.intSEGPermisoKey} className="text-center">{p.vchNombre}</th>)}</tr></thead>
                  <tbody>
                    {ventanas.map((v) => (
                      <tr key={v.id}>
                        <td><button className="text-left hover:text-palma-700" disabled={!editable} onClick={() => todaFila(v)}>{v.nombre}</button></td>
                        {datos.permisos.map((p) => (
                          <td key={p.intSEGPermisoKey} className="text-center">
                            {v.disponibles.includes(p.intSEGPermisoKey)
                              ? <input type="checkbox" className="h-4 w-4 accent-palma-700" disabled={!editable} checked={otorgados[v.id]?.includes(p.intSEGPermisoKey)} onChange={() => toggle(v.id, p.intSEGPermisoKey)} />
                              : <span className="text-stone-200">·</span>}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Tarjeta>
          ))}
        </div>
      )}
    </div>
  )
}
