// Sidebar: navegación del sistema. Los datos del portafolio y los parámetros de
// cada algoritmo se editan en sus vistas respectivas (PanelDatos / PanelParametros).
import { NavLink } from 'react-router-dom'

const NAV = [
  { to: '/', label: '🏠 Inicio', end: true },
  { to: '/modulo1', label: '📊 M1 · Datos y Markowitz' },
  { to: '/modulo2', label: '🧬 M2 · NSGA-II (GA)' },
  { to: '/modulo3', label: '♟️ M3 · Prog. Dinámica' },
  { to: '/modulo4', label: '🏆 M4 · Comparación' },
  { to: '/pasoapaso', label: '🔬 Ejecución paso a paso' },
  { to: '/complejidad', label: '⏱️ Análisis de Complejidad' },
  { to: '/fundamentos', label: '📚 Fundamentos ADA' },
  { to: '/asesor', label: '🤖 Asesor IA' },
  { to: '/reporte', label: '📄 Backtesting & PDF' },
  { to: '/historial', label: '🗂️ Historial' },
  { to: '/modelo-datos', label: '🗃️ Modelo de Datos' },
]

export default function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="marca">Ernesto <span>Investing AI</span></div>
      <div className="sub">Optimización de Portafolio · GA + DP · ADA UNMSM</div>

      <nav>
        {NAV.map((n) => (
          <NavLink key={n.to} to={n.to} end={n.end}
            className={({ isActive }) => (isActive ? 'activo' : '')}>
            {n.label}
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-nota">
        Configura los <b>datos</b> en el panel superior de cada módulo y los <b>parámetros</b> de cada algoritmo en su propia vista.
      </div>
    </aside>
  )
}
