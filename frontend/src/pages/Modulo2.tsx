// Módulo 2 — NSGA-II (Algoritmo Genético): frente de Pareto animado, convergencia
// (hypervolume/IGD), 3 portafolios representativos y simulación de riqueza.
import { useEffect, useRef, useState } from 'react'
import Plot from '../components/Plot'
import { Card, Metric, Spinner, ErrorBox, HelpBox, pct, usd, num } from '../components/ui'
import { useParams } from '../context/ParamsContext'
import TarjetaTeoria from '../components/TarjetaTeoria'
import PanelParametros from '../components/PanelParametros'
import { g } from '../data/glosario'
import { optimizeNSGA2, downloadFile } from '../api/client'
import type { NSGA2Response, PortafolioGA } from '../api/types'

const RF = 0.03
const sharpeDe = (r: number, v: number) => (v > 0 ? (r - RF) / v : 0)

function PiePortafolio({ titulo, port }: { titulo: string; port: PortafolioGA }) {
  return (
    <Card title={titulo} subtitle={`Sharpe ${num(port.sharpe)} · σ ${pct(port.volatilidad)} · μ ${pct(port.retorno)}`}>
      <Plot height={260}
        data={[{
          labels: Object.keys(port.pesos), values: Object.values(port.pesos),
          type: 'pie', hole: 0.45, textinfo: 'label+percent',
          marker: { colors: ['#1F3864', '#800000', '#C5961A', '#2E7D6B', '#6A4C93'] },
        }]}
        layout={{ showlegend: false, margin: { l: 10, r: 10, t: 10, b: 10 } }} />
    </Card>
  )
}

export default function Modulo2() {
  const { params } = useParams()
  const [r, setR] = useState<NSGA2Response | null>(null)
  const [cargando, setCargando] = useState<'' | 'opt' | 'export'>('')
  const [error, setError] = useState('')
  const [frame, setFrame] = useState(0)
  const [playing, setPlaying] = useState(false)
  const timer = useRef<number | null>(null)

  const ejecutar = async () => {
    setError(''); setCargando('opt'); setPlaying(false); setFrame(0)
    try {
      const res = await optimizeNSGA2({ ...params, guardar: true })
      setR(res); setFrame(0); setPlaying(true)
    } catch { setError('Error al ejecutar NSGA-II. ¿Está el backend activo en :8000?') }
    finally { setCargando('') }
  }

  const exportar = async () => {
    setCargando('export')
    try { await downloadFile('/api/nsga2/export', params, 'nsga2_pareto.xlsx') }
    catch { setError('No se pudo exportar el Excel.') }
    finally { setCargando('') }
  }

  // Reproducción de la animación
  useEffect(() => {
    if (!playing || !r) return
    timer.current = window.setInterval(() => {
      setFrame((f) => {
        if (f >= r.snapshots.length - 1) { setPlaying(false); return f }
        return f + 1
      })
    }, 180)
    return () => { if (timer.current) window.clearInterval(timer.current) }
  }, [playing, r])

  const snap = r?.snapshots[Math.min(frame, (r?.snapshots.length ?? 1) - 1)]

  return (
    <div>
      <h1 className="page-title">🧬 Módulo 2 · NSGA-II (Algoritmo Genético)</h1>
      <p className="page-desc">
        Optimización <strong>bi-objetivo</strong> (maximizar retorno, minimizar riesgo) con <strong>DEAP</strong>.
        Genera el <strong>frente de Pareto</strong>, lo compara con la frontera de Markowitz y extrae 3 portafolios
        representativos. Observa la evolución generación a generación y la convergencia (hypervolume ↑, IGD ↓).
      </p>

      <TarjetaTeoria modulo="modulo2" />

      <HelpBox>
        <ul>
          <li><b>Ejecutar NSGA-II</b> evoluciona una población y anima el <b>frente de Pareto</b> generación a generación.</li>
          <li>Cada punto es un portafolio no dominado; el color indica su Sharpe. Usa ▶️/el slider para reproducir.</li>
          <li>La convergencia se ve cuando el <b>hypervolume sube</b> y el <b>IGD baja</b>.</li>
        </ul>
      </HelpBox>

      {error && <ErrorBox mensaje={error} />}

      <PanelParametros algo="nsga2" />

      <div className="row" style={{ marginBottom: 20 }}>
        <button className="btn btn-primario" onClick={ejecutar} disabled={!!cargando}>
          {cargando === 'opt' ? <span className="loader" /> : '🧬'} Ejecutar NSGA-II
        </button>
        <button className="btn btn-outline" onClick={exportar} disabled={!!cargando || !r}>
          {cargando === 'export' ? <span className="loader" /> : '⬇️'} Exportar Excel
        </button>
        <span className="hint">Población {params.poblacion} · {params.generaciones} generaciones</span>
      </div>

      {cargando === 'opt' && !r && <Spinner texto="Evolucionando población (NSGA-II)…" />}

      {r && snap && (
        <>
          <div className="metrics" style={{ marginBottom: 20 }}>
            <Metric label="Sharpe (máx.)" value={num(r.representativos.max_sharpe.sharpe)} tono="buena" ayuda={g('sharpe')} />
            <Metric label="Puntos en el frente" value={r.frente.length} ayuda={g('pareto')} />
            <Metric label="Hypervolume final" value={num(r.convergencia.hypervolume.at(-1) ?? 0, 4)} sub="↑ mejor" ayuda={g('hypervolume')} />
            <Metric label="IGD final" value={num(r.convergencia.igd.at(-1) ?? 0, 4)} sub="↓ mejor" ayuda={g('igd')} />
            <Metric label="Riqueza final" value={usd(r.metricas.riqueza_final ?? 0)} />
          </div>

          <Card title="Frente de Pareto — evolución animada"
            subtitle={`Generación ${snap.generacion} · Hypervolume ${num(snap.hypervolume, 4)} · IGD ${num(snap.igd, 4)}`}
            right={
              <div className="row">
                <button className="btn btn-azul" onClick={() => { if (frame >= r.snapshots.length - 1) setFrame(0); setPlaying(!playing) }}>
                  {playing ? '⏸️ Pausa' : '▶️ Reproducir'}
                </button>
              </div>
            }>
            <Plot height={420}
              data={[
                { x: r.markowitz_frontera.volatilidades, y: r.markowitz_frontera.retornos, type: 'scatter',
                  mode: 'lines', name: 'Frontera Markowitz', line: { color: '#c9c9c9', width: 2, dash: 'dash' } },
                { x: r.frente.map((f) => f.volatilidad), y: r.frente.map((f) => f.retorno), type: 'scatter',
                  mode: 'markers', name: 'Frente final', marker: { color: '#e6e0d0', size: 6 } },
                { x: snap.puntos.map((p) => p.volatilidad), y: snap.puntos.map((p) => p.retorno), type: 'scatter',
                  mode: 'markers', name: `Gen ${snap.generacion}`,
                  marker: {
                    size: 10, color: snap.puntos.map((p) => sharpeDe(p.retorno, p.volatilidad)),
                    colorscale: [[0, '#800000'], [0.5, '#C5961A'], [1, '#1F3864']], showscale: true,
                    colorbar: { title: { text: 'Sharpe' }, thickness: 12 },
                  } },
              ]}
              layout={{ xaxis: { title: { text: 'Volatilidad' }, tickformat: '.0%' },
                yaxis: { title: { text: 'Retorno' }, tickformat: '.0%' }, legend: { orientation: 'h', y: -0.2 } }} />
            <input type="range" min={0} max={r.snapshots.length - 1} value={frame} style={{ width: '100%', marginTop: 8 }}
              onChange={(e) => { setPlaying(false); setFrame(Number(e.target.value)) }} />
          </Card>

          <div className="grid-2">
            <Card title="Convergencia del algoritmo" subtitle="Hypervolume (↑) e IGD (↓) por generación.">
              <Plot height={320}
                data={[
                  { x: r.convergencia.generaciones, y: r.convergencia.hypervolume, type: 'scatter', mode: 'lines',
                    name: 'Hypervolume', line: { color: '#1F3864' } },
                  { x: r.convergencia.generaciones, y: r.convergencia.igd, type: 'scatter', mode: 'lines',
                    name: 'IGD', yaxis: 'y2', line: { color: '#800000' } },
                ]}
                layout={{
                  xaxis: { title: { text: 'Generación' } },
                  yaxis: { title: { text: 'Hypervolume' } },
                  yaxis2: { title: { text: 'IGD' }, overlaying: 'y', side: 'right' },
                  legend: { orientation: 'h', y: -0.2 },
                }} />
            </Card>
            <Card title={`Riqueza — GA rebalanceado (${r.riqueza.frecuencia}) vs Buy & Hold`}
              subtitle={`Capital ${usd(params.capital)}.`}>
              <Plot height={320}
                data={[
                  { x: r.riqueza.buy_hold.fechas, y: r.riqueza.buy_hold.valores, type: 'scatter', mode: 'lines',
                    name: 'Buy & Hold', line: { color: '#C5961A' } },
                  { x: r.riqueza.rebalanceo.fechas, y: r.riqueza.rebalanceo.valores, type: 'scatter', mode: 'lines',
                    name: `GA rebalanceado`, line: { color: '#1F3864' } },
                ]}
                layout={{ yaxis: { tickformat: '$,.0f' }, legend: { orientation: 'h', y: -0.2 } }} />
            </Card>
          </div>

          <div className="grid-3">
            <PiePortafolio titulo="🛡️ Conservador" port={r.representativos.conservador} />
            <PiePortafolio titulo="🚀 Agresivo" port={r.representativos.agresivo} />
            <PiePortafolio titulo="⭐ Máximo Sharpe" port={r.representativos.max_sharpe} />
          </div>
        </>
      )}
    </div>
  )
}
