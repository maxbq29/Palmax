import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { api, getToken, setToken } from './api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [sesion, setSesion] = useState(null)
  const [cargando, setCargando] = useState(!!getToken())

  const cargar = useCallback(async () => {
    if (!getToken()) { setCargando(false); return }
    try { setSesion(await api('/api/auth/me')) } catch { setSesion(null) } finally { setCargando(false) }
  }, [])

  useEffect(() => {
    cargar()
    const salir = () => setSesion(null)
    window.addEventListener('palmax:logout', salir)
    return () => window.removeEventListener('palmax:logout', salir)
  }, [cargar])

  const login = async (usuario, contrasena) => {
    const r = await api('/api/auth/login', { method: 'POST', body: { usuario, contrasena } })
    setToken(r.token)
    setSesion(r.sesion)
    return r
  }
  const logout = () => { setToken(null); setSesion(null) }
  const puede = useCallback(
    (ventana, permiso = 'CONSULTAR') => !!sesion && (sesion.esAdmin || (sesion.permisos[ventana] || []).includes(permiso)),
    [sesion],
  )

  return <AuthContext.Provider value={{ sesion, cargando, login, logout, puede, recargar: cargar }}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)
