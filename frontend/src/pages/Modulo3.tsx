// Módulo 3 — Programación Dinámica: tabla de Bellman (heatmap animado por inducción
// hacia atrás), comparación de 3 estrategias y timeline de rebalanceos.
import { useEffect, useRef, useState } from 'react'
import Plot from '../components/Plot'
import { Card, Spinner, ErrorBox, HelpBox, pct, usd, num } from '../components/ui'
import { useParams } from '../context/ParamsContext'
import TarjetaTeoria from '../components/TarjetaTeoria'
import PanelParametros from '../components/PanelParametros'
import { optimizeDP, downloadFile } from '../api/client'
import type { DPResponse } from '../api/types'

export default function Modulo3() {
  const { params } = useParams()
  const [r, setR] = useState<DPResponse | null>(null)
  const [cargando, setCargando] = useState<'' | 'opt' | 'export'>('')
  const [error, setError] = useState('')
  const [frame, setFrame] = useState(0)   // nº de periodos revelados (desde el último)
  const [playing, setPlaying] = useState(false)
  const timer = useRef<number | null>(null)

  const T = r?.tabla_dp.length ?? 0

  const ejecutar = async () => {
    setError(''); setCargando('opt'); setPlaying(false); setFrame(0)
    try {
      const res = await optimizeDP({ ...params, guardar: true })
      setR(res); setFrame(0); setPlaying(true)
    } catch { setError('Error al ejecutar DP. ¿Está el backend activo en :8000?') }
    finally { setCargando('') }
  }

  const exportar = async () => {
    setCargando('export')
    try { await downloadFile('/api/dp/export', params, 'dp_rebalanceo.xlsx') }
    catch { setError('No se pudo exportar el Excel.') }
    finally { setCargando('') }
  }

  useEffect(() => {
    if (!playing || !r) return
    timer.current = window.setInterval(() => {
      setFrame((f) => { if (f >= T) { setPlaying(false); return f } return f + 1 })
    }, 350)
    return () => { if (timer.current) window.clearInterval(timer.current) }
  }, [playing, r, T])

  // Matriz revelada: la inducción hacia atrás calcula del último periodo al primero.
  const revelados = Math.max(1, frame)
  const z = r
    ? r.tabla_dp.map((fila, t) => (t >= T - revelados ? fila : fila.map(() => null)))
    : []

  return (
    <div>
      <h1 className="page-title">♟️ Módulo 3 · Programación Dinámica</h1>
      <p className="page-desc">
        Rebalanceo multiperiodo por <strong>inducción hacia atrás de Bellman</strong> con costos de transacción.
        El estado es la fracción asignada al portafolio riesgoso (máx. Sharpe) vs. el seguro (mín. varianza),
        discretizada en una grilla. Compara <strong>Buy&Hold</strong>, <strong>DP Optimizado</strong> y
        <strong> Siempre Rebalancear</strong>.
      </p>

      <TarjetaTeoria modulo="modulo3" />

      <HelpBox>
        <ul>
          <li><b>Ejecutar DP</b> resuelve la recurrencia de Bellman y anima el llenado de la <b>tabla DP</b> (del último periodo al primero).</li>
          <li>Cada celda V(estado, periodo) es el mejor valor futuro; la política elige la asignación óptima.</li>
          <li>Compara la riqueza de <b>Buy&Hold</b>, <b>DP Optimizado</b> y <b>Siempre Rebalancear</b>; la ✕ marca cuándo el DP rebalancea.</li>
        </ul>
      </HelpBox>

      {error && <ErrorBox mensaje={error} />}

      <PanelParametros algo="dp" />

      <div className="row" style={{ marginBottom: 20 }}>
        <button className="btn btn-primario" onClick={ejecutar} disabled={!!cargando}>
          {cargando === 'opt' ? <span className="loader" /> : '♟️'} Ejecutar DP
        </button>
        <button className="btn btn-outline" onClick={exportar} disabled={!!cargando || !r}>
          {cargando === 'export' ? <span className="loader" /> : '⬇️'} Exportar Excel
        </button>
        <span className="hint">Horizonte {params.horizonte} periodos · λ {params.costo_transaccion} · paso {params.paso_grilla}</span>
      </div>

      {cargando === 'opt' && !r && <Spinner texto="Resolviendo Bellman (backward induction)…" />}

      {r && (
        <>
          <div className="grid-3" style={{ marginBottom: 20 }}>
            {(['buy_hold', 'dp', 'siempre'] as const).map((k) => {
              const nombre = { buy_hold: 'Buy & Hold', dp: 'DP Optimizado', siempre: 'Siempre Rebalancear' }[k]
              const m = r.metricas[k]
              return (
                <div key={k} className={`metric ${k === 'dp' ? 'buena' : ''}`}>
                  <div className="m-label">{nombre}</div>
                  <div className="m-value">{usd(m.riqueza_final)}</div>
                  <div className="m-sub">Sharpe {num(m.sharpe)} · DD {pct(m.max_drawdown)}
                    {m.costo_acumulado != null && <> · costo {usd(m.costo_acumulado)}</>}</div>
                </div>
              )
            })}
          </div>

          <Card title="Tabla DP — llenado por inducción hacia atrás"
            subtitle={`Valor óptimo V(estado, periodo). Revelando del último periodo al primero (${Math.min(revelados, T)}/${T}).`}
            right={
              <button className="btn btn-azul" onClick={() => { if (frame >= T) setFrame(0); setPlaying(!playing) }}>
                {playing ? '⏸️ Pausa' : '▶️ Reproducir'}
              </button>
            }>
            <Plot height={360}
              data={[{
                z, x: r.grid.map((a) => `a=${a}`), y: r.tabla_dp.map((_, t) => `t=${t}`),
                type: 'heatmap', colorscale: [[0, '#ffffff'], [0.5, '#C5961A'], [1, '#1F3864']],
                hovertemplate: 'estado %{x} · periodo %{y}<br>V=%{z}<extra></extra>', showscale: true,
              }]}
              layout={{ xaxis: { title: { text: 'Estado (asignación al riesgoso)' } },
                yaxis: { title: { text: 'Periodo' }, autorange: 'reversed' } }} />
            <input type="range" min={0} max={T} value={frame} style={{ width: '100%', marginTop: 8 }}
              onChange={(e) => { setPlaying(false); setFrame(Number(e.target.value)) }} />
          </Card>

          <div className="grid-2">
            <Card title="Evolución de riqueza — 3 estrategias" subtitle={`Capital ${usd(params.capital)}.`}>
              <Plot height={340}
                data={[
                  { x: r.estrategias.buy_hold.fechas, y: r.estrategias.buy_hold.valores, type: 'scatter', mode: 'lines',
                    name: 'Buy & Hold', line: { color: '#C5961A' } },
                  { x: r.estrategias.siempre.fechas, y: r.estrategias.siempre.valores, type: 'scatter', mode: 'lines',
                    name: 'Siempre Rebalancear', line: { color: '#800000' } },
                  { x: r.estrategias.dp.fechas, y: r.estrategias.dp.valores, type: 'scatter', mode: 'lines',
                    name: 'DP Optimizado', line: { color: '#1F3864', width: 3 } },
                ]}
                layout={{ yaxis: { tickformat: '$,.0f' }, legend: { orientation: 'h', y: -0.2 } }} />
            </Card>

            <Card title="Política DP — asignación al riesgoso por periodo"
              subtitle={`Timeline: ${r.eventos_rebalanceo.length} rebalanceo(s). 1 = 100% máx. Sharpe, 0 = 100% mín. varianza.`}>
              <Plot height={340}
                data={[
                  { x: r.trayectoria_dp.map((_, t) => t), y: r.trayectoria_dp, type: 'scatter',
                    mode: 'lines+markers', line: { shape: 'hv', color: '#1F3864' }, name: 'Asignación' },
                  { x: r.eventos_rebalanceo.map((e) => e.periodo),
                    y: r.eventos_rebalanceo.map((e) => r.trayectoria_dp[e.periodo]), type: 'scatter',
                    mode: 'markers', name: 'Rebalanceo', marker: { color: '#800000', size: 12, symbol: 'x' } },
                ]}
                layout={{ xaxis: { title: { text: 'Periodo' } }, yaxis: { title: { text: 'Asignación' }, range: [-0.1, 1.1] },
                  legend: { orientation: 'h', y: -0.2 } }} />
            </Card>
          </div>
        </>
      )}
    </div>
  )
}
