import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createHashRouter, RouterProvider } from 'react-router-dom'
import './theme.css'
import { ParamsProvider } from './context/ParamsContext'
import Layout from './components/Layout'
import Home from './pages/Home'
import Modulo1 from './pages/Modulo1'
import Placeholder from './pages/Placeholder'

// HashRouter: compatible con hosting estático (GitHub Pages) sin config de servidor.
const router = createHashRouter([
  {
    path: '/',
    element: <Layout />,
    children: [
      { index: true, element: <Home /> },
      { path: 'modulo1', element: <Modulo1 /> },
      { path: 'modulo2', element: <Placeholder titulo="🧬 Módulo 2 · NSGA-II (GA)" desc="Optimización multiobjetivo con Algoritmo Genético y frente de Pareto animado." /> },
      { path: 'modulo3', element: <Placeholder titulo="♟️ Módulo 3 · Programación Dinámica" desc="Rebalanceo de Bellman con costos de transacción y tabla DP animada." /> },
      { path: 'modulo4', element: <Placeholder titulo="🏆 Módulo 4 · Comparación cruzada" desc="GA vs DP vs Markowitz vs Buy&Hold con ranking automático." /> },
      { path: 'complejidad', element: <Placeholder titulo="⏱️ Análisis de Complejidad" desc="Tiempo de ejecución empírico vs. tamaño del problema." /> },
      { path: 'asesor', element: <Placeholder titulo="🤖 Asesor IA" desc="Interpretación de resultados en lenguaje natural." /> },
      { path: 'historial', element: <Placeholder titulo="🗂️ Historial de corridas" desc="Corridas guardadas en la base de datos." /> },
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
