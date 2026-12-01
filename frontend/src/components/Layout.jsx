import { useState } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { BookOpen, Boxes, ChevronDown, Home, KeyRound, LogOut, Menu, Shield, ShoppingCart, Wallet, X } from 'lucide-react'
import { useAuth } from '../auth'
import { api } from '../api'
import { Boton, Campo, Entrada, Modal, cx, useAvisos } from './ui'

const ICONOS = { COM: ShoppingCart, INV: Boxes, PTO: Wallet, GEN: BookOpen, SEG: Shield }

function CambioContrasena({ abierto, onCerrar, obligatorio }) {
  const [d, setD] = useState({ actual: '', nueva: '', confirmar: '' })
  const avisar = useAvisos()
  const guardar = async () => {
    if (d.nueva !== d.confirmar) return avisar('La confirmación no coincide', 'error')
    try {
      await api('/api/auth/cambiar-contrasena', { method: 'POST', body: { actual: d.actual, nueva: d.nueva } })
      avisar('Contraseña actualizada')
      onCerrar(true)
    } catch (e) { avisar(e.message, 'error') }
  }
  return (
    <Modal abierto={abierto} titulo="Cambiar contraseña" onCerrar={obligatorio ? undefined : onCerrar} ancho="max-w-sm"
      pie={<>{!obligatorio && <Boton variante="secundario" onClick={() => onCerrar()}>Cancelar</Boton>}<Boton onClick={guardar}>Guardar</Boton></>}>
      <div className="space-y-3">
        {obligatorio && <p className="rounded-md bg-amber-50 px-3 py-2 text-sm text-amber-800">Debe cambiar su contraseña antes de continuar.</p>}
        {[['actual', 'Contraseña actual'], ['nueva', 'Nueva contraseña (mín. 8)'], ['confirmar', 'Confirmar']].map(([k, l]) => (
          <Campo key={k} etiqueta={l}><Entrada type="password" value={d[k]} onChange={(e) => setD({ ...d, [k]: e.target.value })} /></Campo>
        ))}
      </div>
    </Modal>
  )
}

export default function Layout() {
  const { sesion, logout, recargar } = useAuth()
  const { pathname } = useLocation()
  const [abierto, setAbierto] = useState(false)
  const [cerrados, setCerrados] = useState({})
  const [pwd, setPwd] = useState(false)

  const enlace = ({ isActive }) => cx('flex items-center gap-2 rounded-md px-3 py-1.5 text-sm transition',
    isActive ? 'bg-white/15 font-medium text-white' : 'text-palma-100/80 hover:bg-white/10 hover:text-white')

  const menu = (
    <nav className="flex-1 space-y-3 overflow-y-auto px-3 py-4">
      <NavLink to="/" end className={enlace} onClick={() => setAbierto(false)}><Home className="h-4 w-4" />Inicio</NavLink>
      {sesion.menu.map((mod) => {
        const Icono = ICONOS[mod.clave] || BookOpen
        const activo = mod.ventanas.some((v) => pathname.startsWith(v.ruta))
        const cerrado = cerrados[mod.clave] ?? (!activo && mod.clave !== 'COM')
        return (
          <div key={mod.clave}>
            <button className="flex w-full items-center gap-2 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-palma-100/60 hover:text-white"
              onClick={() => setCerrados({ ...cerrados, [mod.clave]: !cerrado })}>
              <Icono className="h-4 w-4" /><span className="flex-1 text-left">{mod.nombre}</span>
              <ChevronDown className={cx('h-3.5 w-3.5 transition', cerrado && '-rotate-90')} />
            </button>
            {!cerrado && (
              <div className="mt-1 space-y-0.5 pl-3">
                {mod.ventanas.map((v) => <NavLink key={v.clave} to={v.ruta} className={enlace} onClick={() => setAbierto(false)}>{v.nombre}</NavLink>)}
              </div>
            )}
          </div>
        )
      })}
    </nav>
  )

  return (
    <div className="flex h-full">
      <aside className={cx('no-print fixed inset-y-0 left-0 z-40 flex w-64 flex-col bg-palma-900 transition-transform lg:static lg:translate-x-0',
        abierto ? 'translate-x-0' : '-translate-x-full')}>
        <div className="flex items-center gap-2 border-b border-white/10 px-4 py-3">
          <img src="/palma.svg" alt="" className="h-8 w-8" />
          <div className="flex-1"><div className="font-semibold text-white">Palmax</div><div className="text-xs text-palma-100/60">ERP · Backoffice</div></div>
          <button className="text-white lg:hidden" onClick={() => setAbierto(false)} aria-label="Cerrar menú"><X className="h-5 w-5" /></button>
        </div>
        {menu}
      </aside>
      {abierto && <div className="fixed inset-0 z-30 bg-black/30 lg:hidden" onClick={() => setAbierto(false)} />}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="no-print flex items-center gap-3 border-b border-stone-200 bg-white px-4 py-2">
          <button className="lg:hidden" onClick={() => setAbierto(true)} aria-label="Abrir menú"><Menu className="h-5 w-5" /></button>
          <div className="flex-1" />
          <div className="text-right leading-tight">
            <div className="text-sm font-medium">{sesion.nombre}</div>
            <div className="text-xs text-stone-500">{sesion.perfil}</div>
          </div>
          <Boton variante="fantasma" icono={KeyRound} title="Cambiar contraseña" onClick={() => setPwd(true)} />
          <Boton variante="fantasma" icono={LogOut} title="Cerrar sesión" onClick={logout} />
        </header>
        <main className="flex-1 overflow-y-auto p-4 lg:p-6"><Outlet /></main>
      </div>
      <CambioContrasena abierto={pwd || sesion.cambiarContrasena} obligatorio={sesion.cambiarContrasena}
        onCerrar={(cambiada) => { setPwd(false); if (cambiada) recargar() }} />
    </div>
  )
}
