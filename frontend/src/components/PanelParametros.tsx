// Panel de parámetros específicos de un algoritmo, para editarlos EN SU PROPIO
// módulo (NSGA-II en el Módulo 2, DP en el Módulo 3), en orden.
import { useParams } from '../context/ParamsContext'
import type { SidebarParams } from '../api/types'

function Slider({ label, campo, min, max, step, fmt }: {
  label: string; campo: keyof SidebarParams; min: number; max: number; step: number; fmt?: (v: number) => string
}) {
  const { params, setParams } = useParams()
  const v = params[campo] as number
  return (
    <div className="campo-x">
      <label>{label} <b style={{ color: 'var(--granate)', float: 'right' }}>{fmt ? fmt(v) : v}</b></label>
      <input type="range" min={min} max={max} step={step} value={v}
        onChange={(e) => setParams({ [campo]: Number(e.target.value) } as Partial<SidebarParams>)} />
    </div>
  )
}

const CONFIG = {
  nsga2: { titulo: '🧬 Parámetros del Algoritmo Genético (NSGA-II)', sliders: (
    <>
      <Slider label="Población (MU)" campo="poblacion" min={50} max={300} step={10} />
      <Slider label="Generaciones (NGEN)" campo="generaciones" min={30} max={200} step={10} />
      <Slider label="Prob. de cruce" campo="prob_cruce" min={0.5} max={1} step={0.05} fmt={(v) => v.toFixed(2)} />
      <Slider label="Prob. de mutación" campo="prob_mutacion" min={0.05} max={0.5} step={0.05} fmt={(v) => v.toFixed(2)} />
    </>
  ) },
  dp: { titulo: '♟️ Parámetros de Programación Dinámica', sliders: (
    <>
      <Slider label="Costo de transacción (λ)" campo="costo_transaccion" min={0.0001} max={0.01} step={0.0001} fmt={(v) => v.toFixed(4)} />
      <Slider label="Horizonte (periodos)" campo="horizonte" min={4} max={52} step={1} />
      <Slider label="Paso de grilla" campo="paso_grilla" min={0.02} max={0.2} step={0.02} fmt={(v) => v.toFixed(2)} />
    </>
  ) },
}

export default function PanelParametros({ algo }: { algo: 'nsga2' | 'dp' }) {
  const c = CONFIG[algo]
  return (
    <div className="panel-params">
      <div className="pp-titulo">{c.titulo}</div>
      <div className="pp-grid">{c.sliders}</div>
    </div>
  )
}
