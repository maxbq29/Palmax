import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './auth'
import Layout from './components/Layout'
import { Cargando } from './components/ui'
import Login from './pages/Login'
import Inicio from './pages/Inicio'
import CatalogoGenerico from './pages/CatalogoGenerico'
import Usuarios from './pages/seguridad/Usuarios'
import PermisosPerfil from './pages/seguridad/PermisosPerfil'
import PermisosVentana from './pages/seguridad/PermisosVentana'
import Proveedores from './pages/compras/Proveedores'
import Requisiciones from './pages/compras/Requisiciones'
import RequisicionForm from './pages/compras/RequisicionForm'
import RequisicionDetalle from './pages/compras/RequisicionDetalle'
import OrdenesCompra from './pages/compras/OrdenesCompra'
import OrdenCompraForm from './pages/compras/OrdenCompraForm'
import OrdenCompraDetalle from './pages/compras/OrdenCompraDetalle'
import Entradas from './pages/compras/Entradas'
import EntradaForm from './pages/compras/EntradaForm'
import EntradaDetalle from './pages/compras/EntradaDetalle'
import Presupuestos from './pages/presupuesto/Presupuestos'
import Disponible from './pages/presupuesto/Disponible'
import Existencias from './pages/inventario/Existencias'
import Kardex from './pages/inventario/Kardex'

export default function App() {
  const { sesion, cargando } = useAuth()
  if (cargando) return <Cargando />
  if (!sesion) return <Login />
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Inicio />} />
        <Route path="catalogos/:clave" element={<CatalogoGenerico />} />
        <Route path="seguridad/usuarios" element={<Usuarios />} />
        <Route path="seguridad/permisos-perfil" element={<PermisosPerfil />} />
        <Route path="seguridad/permisos-ventana" element={<PermisosVentana />} />
        <Route path="compras/proveedores" element={<Proveedores />} />
        <Route path="compras/requisiciones" element={<Requisiciones />} />
        <Route path="compras/requisiciones/nueva" element={<RequisicionForm />} />
        <Route path="compras/requisiciones/:id" element={<RequisicionDetalle />} />
        <Route path="compras/requisiciones/:id/editar" element={<RequisicionForm />} />
        <Route path="compras/ordenes" element={<OrdenesCompra />} />
        <Route path="compras/ordenes/nueva" element={<OrdenCompraForm />} />
        <Route path="compras/ordenes/:id" element={<OrdenCompraDetalle />} />
        <Route path="compras/ordenes/:id/editar" element={<OrdenCompraForm />} />
        <Route path="compras/entradas/:tipo" element={<Entradas />} />
        <Route path="compras/entradas/:tipo/nueva" element={<EntradaForm />} />
        <Route path="compras/entradas/:tipo/:id" element={<EntradaDetalle />} />
        <Route path="presupuesto/presupuestos" element={<Presupuestos />} />
        <Route path="presupuesto/disponible" element={<Disponible />} />
        <Route path="inventario/existencias" element={<Existencias />} />
        <Route path="inventario/kardex" element={<Kardex />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  )
}
