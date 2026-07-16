import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createHashRouter, RouterProvider } from 'react-router-dom'
import './theme.css'
import { ParamsProvider } from './context/ParamsContext'
import Layout from './components/Layout'
import Home from './pages/Home'
import Modulo1 from './pages/Modulo1'
import Modulo2 from './pages/Modulo2'
import Modulo3 from './pages/Modulo3'
import Modulo4 from './pages/Modulo4'
import PasoAPaso from './pages/PasoAPaso'
import Complejidad from './pages/Complejidad'
import Asesor from './pages/Asesor'
import Reporte from './pages/Reporte'
import Historial from './pages/Historial'
import ModeloDatos from './pages/ModeloDatos'
import Fundamentos from './pages/Fundamentos'

// HashRouter: compatible con hosting estático (GitHub Pages) sin config de servidor.
const router = createHashRouter([
  {
    path: '/',
    element: <Layout />,
    children: [
      { index: true, element: <Home /> },
      { path: 'modulo1', element: <Modulo1 /> },
      { path: 'modulo2', element: <Modulo2 /> },
      { path: 'modulo3', element: <Modulo3 /> },
      { path: 'modulo4', element: <Modulo4 /> },
      { path: 'pasoapaso', element: <PasoAPaso /> },
      { path: 'complejidad', element: <Complejidad /> },
      { path: 'asesor', element: <Asesor /> },
      { path: 'reporte', element: <Reporte /> },
      { path: 'historial', element: <Historial /> },
      { path: 'modelo-datos', element: <ModeloDatos /> },
      { path: 'fundamentos', element: <Fundamentos /> },
    ],
  },
])

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ParamsProvider>
      <RouterProvider router={router} />
    </ParamsProvider>
  </StrictMode>,
)
