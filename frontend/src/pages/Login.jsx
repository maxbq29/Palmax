import { useState } from 'react'
import { LogIn } from 'lucide-react'
import { useAuth } from '../auth'
import { Boton, Campo, Entrada } from '../components/ui'

export default function Login() {
  const { login } = useAuth()
  const [usuario, setUsuario] = useState('')
  const [contrasena, setContrasena] = useState('')
  const [error, setError] = useState('')
  const [enviando, setEnviando] = useState(false)

  const entrar = async (e) => {
    e.preventDefault()
    setError('')
    setEnviando(true)
    try { await login(usuario, contrasena) } catch (err) { setError(err.message) } finally { setEnviando(false) }
  }

  return (
    <div className="flex min-h-full items-center justify-center bg-gradient-to-br from-palma-900 via-palma-800 to-palma-700 p-4">
      <form onSubmit={entrar} className="w-full max-w-sm rounded-xl bg-white p-6 shadow-2xl">
        <div className="mb-6 flex items-center gap-3">
          <img src="/palma.svg" alt="" className="h-12 w-12" />
          <div>
            <h1 className="text-xl font-semibold text-palma-900">Palmax ERP</h1>
            <p className="text-sm text-stone-500">Cultivo · Transporte · Extracción</p>
          </div>
        </div>
        <div className="space-y-3">
          <Campo etiqueta="Usuario"><Entrada autoFocus value={usuario} onChange={(e) => setUsuario(e.target.value)} autoComplete="username" /></Campo>
          <Campo etiqueta="Contraseña"><Entrada type="password" value={contrasena} onChange={(e) => setContrasena(e.target.value)} autoComplete="current-password" /></Campo>
          {error && <p className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
          <Boton type="submit" icono={LogIn} cargando={enviando} className="w-full py-2">Entrar</Boton>
        </div>
      </form>
    </div>
  )
}
