// Ejecución paso a paso (SSE): muestra el código del algoritmo con la línea actual
// resaltada, una consola de salida en vivo y el gráfico del estado, en tiempo real.
import { useEffect, useRef, useState } from 'react'
import Plot from '../components/Plot'
import { Card, ErrorBox } from '../components/ui'
import PanelParametros from '../components/PanelParametros'
import { useParams } from '../context/ParamsContext'
import { API_BASE } from '../api/client'

type Algo = 'markowitz' | 'nsga2' | 'dp' | 'branch_and_bound' | 'simulated_annealing'

interface Estado { tipo: string; [k: string]: unknown }
interface LineaConsola { paso: number; fase: string; texto: string }

const ALGOS: { id: Algo; nombre: string }[] = [
  { id: 'markowitz', nombre: '📊 Markowitz (frontera)' },
  { id: 'nsga2', nombre: '🧬 NSGA-II (genético)' },
  { id: 'dp', nombre: '♟️ Programación Dinámica' },
  { id: 'branch_and_bound', nombre: '🌳 Branch & Bound (cardinalidad)' },
  { id: 'simulated_annealing', nombre: '🔥 Simulated Annealing' },
]

export default function PasoAPaso() {
  const { params } = useParams()
  const [algo, setAlgo] = useState<Algo>('nsga2')
  const [velocidad, setVelocidad] = useState('medio')
  const [running, setRunning] = useState(false)
  const [codigo, setCodigo] = useState<string[]>([])
  const [linea, setLinea] = useState<number[]>([])
  const [consola, setConsola] = useState<LineaConsola[]>([])
  const [estado, setEstado] = useState<Estado | null>(null)
  const [error, setError] = useState('')
  const esRef = useRef<EventSource | null>(null)
  const consolaRef = useRef<HTMLDivElement | null>(null)

  const detener = () => { esRef.current?.close(); esRef.current = null; setRunning(false) }

  const construirUrl = () => {
    const q = new URLSearchParams({
      tickers: params.tickers.join(','), inicio: params.inicio, fin: params.fin,
      use_live: String(params.use_live), velocidad,
    })
    if (algo === 'nsga2') {
      q.set('poblacion', String(params.poblacion)); q.set('generaciones', String(params.generaciones))
      q.set('prob_cruce', String(params.prob_cruce)); q.set('prob_mutacion', String(params.prob_mutacion))
    } else if (algo === 'dp') {
      q.set('horizonte', String(params.horizonte)); q.set('costo_transaccion', String(params.costo_transaccion))
      q.set('paso_grilla', String(params.paso_grilla))
    }
    return `${API_BASE}/api/stream/${algo}?${q.toString()}`
  }

  const iniciar = () => {
    detener(); setError(''); setCodigo([]); setLinea([]); setConsola([]); setEstado(null)
    const es = new EventSource(construirUrl())
    esRef.current = es
    setRunning(true)
    es.onmessage = (e) => {
      const ev = JSON.parse(e.data)
      if (ev.tipo === 'init') setCodigo(ev.codigo)
      else if (ev.tipo === 'paso') {
        setLinea(Array.isArray(ev.linea) ? ev.linea : [ev.linea])
        setConsola((c) => [...c, { paso: ev.paso, fase: ev.fase, texto: ev.consola }])
        if (ev.estado) setEstado(ev.estado)
      } else if (ev.tipo === 'fin') detener()
      else if (ev.tipo === 'error') { setError(ev.mensaje); detener() }
    }
    es.onerror = () => { setError('Conexión SSE interrumpida. ¿Está el backend activo en :8000?'); detener() }
  }

  // Limpieza al desmontar
  useEffect(() => () => detener(), [])
  // Auto-scroll de la consola
  useEffect(() => { if (consolaRef.current) consolaRef.current.scrollTop = consolaRef.current.scrollHeight }, [consola])

  return (
    <div>
      <h1 className="page-title">🔬 Ejecución paso a paso</h1>
      <p className="page-desc">
        Observa cómo se ejecuta cada algoritmo <strong>en vivo</strong> (Server-Sent Events): la línea de código
        que corre, la <strong>consola</strong> de salida y el <strong>estado</strong> parcial del algoritmo,
        paso a paso.
      </p>

      {error && <ErrorBox mensaje={error} />}

      <div className="row" style={{ marginBottom: 18 }}>
        <select value={algo} onChange={(e) => { detener(); setAlgo(e.target.value as Algo) }}
          style={{ padding: '9px 12px', borderRadius: 8, border: '1px solid var(--borde)' }}>
          {ALGOS.map((a) => <option key={a.id} value={a.id}>{a.nombre}</option>)}
        </select>
        <select value={velocidad} onChange={(e) => setVelocidad(e.target.value)}
          style={{ padding: '9px 12px', borderRadius: 8, border: '1px solid var(--borde)' }}>
          <option value="lento">🐢 Lento</option>
          <option value="medio">▶️ Medio</option>
          <option value="rapido">⚡ Rápido</option>
        </select>
        {!running
          ? <button className="btn btn-primario" onClick={iniciar}>▶️ Iniciar ejecución</button>
          : <button className="btn btn-azul" onClick={detener}>⏹️ Detener</button>}
        {running && <span className="row hint"><span className="loader" style={{ borderTopColor: 'var(--azul)' }} /> ejecutando…</span>}
      </div>

      {(algo === 'nsga2' || algo === 'dp') && <PanelParametros algo={algo} />}

      <div className="exec-grid">
        <Card title="Código" subtitle="La línea resaltada es el paso en ejecución.">
          <div className="codigo">
            {codigo.length === 0 && <div className="cl"><span className="ln"></span>Pulsa «Iniciar ejecución».</div>}
            {codigo.map((l, i) => (
              <div key={i} className={`cl ${linea.includes(i) ? 'activa' : ''}`}>
                <span className="ln">{i + 1}</span>{l || ' '}
              </div>
            ))}
          </div>
        </Card>

        <Card title="Consola de salida" subtitle="Log de la ejecución en tiempo real.">
          <div className="consola" ref={consolaRef}>
            {consola.length === 0 && <div className="cline">— esperando ejecución —</div>}
            {consola.map((c, i) => (
              <div key={i} className="cline">
                <span className="p">[{c.paso}]</span>
                {c.fase && <span className="fase">{c.fase} · </span>}{c.texto}
              </div>
            ))}
          </div>
        </Card>
      </div>

      <Card title="Estado del algoritmo" subtitle="Salida/estructura parcial en el paso actual.">
        <EstadoGrafico estado={estado} />
      </Card>
    </div>
  )
}

function EstadoGrafico({ estado }: { estado: Estado | null }) {
  if (!estado) return <div className="spinner-box">El estado aparecerá conforme avance la ejecución.</div>

  if (estado.tipo === 'frontera') {
    const vol = estado.volatilidades as number[]; const ret = estado.retornos as number[]
    return <Plot height={340}
      data={[{ x: vol, y: ret, type: 'scatter', mode: 'lines+markers', name: 'Frontera',
        line: { color: '#1F3864' }, marker: { color: '#C5961A', size: 6 } }]}
      layout={{ xaxis: { title: { text: 'Volatilidad' }, tickformat: '.0%' },
        yaxis: { title: { text: 'Retorno' }, tickformat: '.0%' } }} />
  }

  if (estado.tipo === 'pareto') {
    const pts = estado.puntos as { volatilidad: number; retorno: number }[]
    return <Plot height={340}
      data={[{ x: pts.map((p) => p.volatilidad), y: pts.map((p) => p.retorno), type: 'scatter', mode: 'markers',
        marker: { color: '#800000', size: 9 }, name: `Gen ${estado.generacion}` }]}
      layout={{ title: { text: `Gen ${estado.generacion} · HV ${Number(estado.hypervolume).toFixed(4)} · IGD ${Number(estado.igd).toFixed(4)}` },
        xaxis: { title: { text: 'Volatilidad' }, tickformat: '.0%' }, yaxis: { title: { text: 'Retorno' }, tickformat: '.0%' } }} />
  }

  if (estado.tipo === 'dp') {
    const z = estado.z as (number | null)[][]; const grid = estado.grid as number[]
    return <Plot height={360}
      data={[{ z, x: grid.map((a) => `a=${a}`), y: z.map((_, t) => `t=${t}`), type: 'heatmap',
        colorscale: [[0, '#ffffff'], [0.5, '#C5961A'], [1, '#1F3864']],
        hovertemplate: 'estado %{x} · periodo %{y}<br>V=%{z}<extra></extra>' }]}
      layout={{ title: { text: `Backward induction — periodo ${estado.periodo}` },
        xaxis: { title: { text: 'Estado' } }, yaxis: { title: { text: 'Periodo' }, autorange: 'reversed' } }} />
  }

  if (estado.tipo === 'bb') {
    return <Plot height={340}
      data={[{ x: estado.x as number[], y: estado.y as number[], type: 'scatter', mode: 'lines+markers',
        line: { color: '#1F3864', shape: 'hv' }, marker: { color: '#C5961A' }, name: 'Mejor Sharpe' }]}
      layout={{ title: { text: `Explorados ${estado.explorados} · Podados ${estado.podados}` },
        xaxis: { title: { text: 'Hojas evaluadas' } }, yaxis: { title: { text: 'Mejor Sharpe' } } }} />
  }

  if (estado.tipo === 'sa') {
    return <Plot height={340}
      data={[
        { x: estado.x as number[], y: estado.actual as number[], type: 'scatter', mode: 'lines',
          line: { color: '#C5961A' }, name: 'Sharpe actual' },
        { x: estado.x as number[], y: estado.mejor as number[], type: 'scatter', mode: 'lines',
          line: { color: '#1F3864', width: 3 }, name: 'Mejor Sharpe' },
      ]}
      layout={{ xaxis: { title: { text: 'Iteración' } }, yaxis: { title: { text: 'Sharpe' } }, legend: { orientation: 'h', y: -0.2 } }} />
  }

  return <div className="spinner-box">Estado: {estado.tipo}</div>
}
