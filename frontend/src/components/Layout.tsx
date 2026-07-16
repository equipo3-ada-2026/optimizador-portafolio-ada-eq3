// Estructura general: sidebar fijo + contenido con la ruta activa.
import { Outlet } from 'react-router-dom'
import Sidebar from './Sidebar'
import { useParams } from '../context/ParamsContext'
import { Disclaimer } from './ui'

export default function Layout() {
  const { config } = useParams()
  return (
    <div className="app">
      <Sidebar />
      <main className="contenido">
        <Outlet />
        <Disclaimer texto={config?.disclaimer ??
          'Los datos y resultados son simulaciones con fines académicos y no constituyen asesoría de inversión.'} />
      </main>
    </div>
  )
}
