// Estructura general: sidebar fijo + panel de datos (donde aplica) + ruta activa.
import { Outlet, useLocation } from 'react-router-dom'
import Sidebar from './Sidebar'
import PanelDatos from './PanelDatos'
import { useParams } from '../context/ParamsContext'
import { Disclaimer } from './ui'

// Rutas que NO necesitan los datos del portafolio (no muestran el panel).
const SIN_DATOS = ['/', '/fundamentos', '/modelo-datos', '/historial']

export default function Layout() {
  const { config } = useParams()
  const { pathname } = useLocation()
  const mostrarDatos = !SIN_DATOS.includes(pathname)

  return (
    <div className="app">
      <Sidebar />
      <main className="contenido">
        {mostrarDatos && <PanelDatos />}
        <Outlet />
        <Disclaimer texto={config?.disclaimer ??
          'Los datos y resultados son simulaciones con fines académicos y no constituyen asesoría de inversión.'} />
      </main>
    </div>
  )
}
