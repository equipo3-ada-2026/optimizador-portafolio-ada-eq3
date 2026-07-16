// Sidebar global: parámetros de datos y de los algoritmos (visible en todas las páginas).
import { NavLink } from 'react-router-dom'
import { useParams } from '../context/ParamsContext'
import type { SidebarParams } from '../api/types'

function Slider({ label, campo, min, max, step, fmt }: {
  label: string; campo: keyof SidebarParams; min: number; max: number; step: number
  fmt?: (v: number) => string
}) {
  const { params, setParams } = useParams()
  const v = params[campo] as number
  return (
    <div className="campo">
      <label>{label}<span className="rango-val">{fmt ? fmt(v) : v}</span></label>
      <input type="range" min={min} max={max} step={step} value={v}
        onChange={(e) => setParams({ [campo]: Number(e.target.value) } as Partial<SidebarParams>)} />
    </div>
  )
}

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
  const { params, setParams } = useParams()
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

      <h4>Datos del portafolio</h4>
      <div className="campo">
        <label>Tickers (separados por coma)</label>
        <input value={params.tickers.join(', ')}
          onChange={(e) => setParams({ tickers: e.target.value.split(',').map((s) => s.trim()).filter(Boolean) })} />
      </div>
      <div className="row" style={{ gap: 8 }}>
        <div className="campo" style={{ flex: 1 }}>
          <label>Inicio</label>
          <input type="date" value={params.inicio} onChange={(e) => setParams({ inicio: e.target.value })} />
        </div>
        <div className="campo" style={{ flex: 1 }}>
          <label>Fin</label>
          <input type="date" value={params.fin} onChange={(e) => setParams({ fin: e.target.value })} />
        </div>
      </div>
      <div className="campo">
        <label>Capital inicial (USD)</label>
        <input type="number" value={params.capital} onChange={(e) => setParams({ capital: Number(e.target.value) })} />
      </div>
      <div className="campo">
        <label>Frecuencia de rebalanceo</label>
        <select value={params.rebalanceo} onChange={(e) => setParams({ rebalanceo: e.target.value })}>
          {['Semanal', 'Mensual', 'Trimestral'].map((f) => <option key={f}>{f}</option>)}
        </select>
      </div>
      <div className="campo check">
        <input id="live" type="checkbox" checked={params.use_live}
          onChange={(e) => setParams({ use_live: e.target.checked })} />
        <label htmlFor="live" style={{ margin: 0 }}>Usar datos en vivo (Yahoo Finance)</label>
      </div>

      <h4>Algoritmo Genético (NSGA-II)</h4>
      <Slider label="Población (MU)" campo="poblacion" min={50} max={300} step={10} />
      <Slider label="Generaciones (NGEN)" campo="generaciones" min={30} max={200} step={10} />
      <Slider label="Prob. cruce" campo="prob_cruce" min={0.5} max={1} step={0.05} fmt={(v) => v.toFixed(2)} />
      <Slider label="Prob. mutación" campo="prob_mutacion" min={0.05} max={0.5} step={0.05} fmt={(v) => v.toFixed(2)} />

      <h4>Programación Dinámica</h4>
      <Slider label="Costo transacción (λ)" campo="costo_transaccion" min={0.0001} max={0.01} step={0.0001} fmt={(v) => v.toFixed(4)} />
      <Slider label="Horizonte (periodos)" campo="horizonte" min={4} max={52} step={1} />
      <Slider label="Paso de grilla" campo="paso_grilla" min={0.02} max={0.2} step={0.02} fmt={(v) => v.toFixed(2)} />
    </aside>
  )
}
