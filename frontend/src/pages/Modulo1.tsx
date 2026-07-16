// Módulo 1 — Datos y Markowitz: carga de datos, frontera eficiente, portafolios
// óptimos, simulación de riqueza y exportación a Excel.
import { useState } from 'react'
import Plot from '../components/Plot'
import { Card, Metric, Spinner, ErrorBox, HelpBox, pct, usd, num } from '../components/ui'
import TarjetaTeoria from '../components/TarjetaTeoria'
import { g } from '../data/glosario'
import { useParams } from '../context/ParamsContext'
import { loadData, optimizeMarkowitz, downloadFile } from '../api/client'
import type { DataLoadResponse, MarkowitzResponse } from '../api/types'

export default function Modulo1() {
  const { params } = useParams()
  const [datos, setDatos] = useState<DataLoadResponse | null>(null)
  const [mk, setMk] = useState<MarkowitzResponse | null>(null)
  const [cargando, setCargando] = useState<'' | 'datos' | 'opt' | 'export'>('')
  const [error, setError] = useState('')

  const cargarDatos = async () => {
    setError(''); setCargando('datos')
    try { setDatos(await loadData(params)) }
    catch { setError('No se pudieron cargar los datos. ¿Está el backend activo en :8000?') }
    finally { setCargando('') }
  }

  const optimizar = async () => {
    setError(''); setCargando('opt')
    try {
      if (!datos) setDatos(await loadData(params))
      setMk(await optimizeMarkowitz({ ...params, guardar: true }))
    } catch { setError('Error al optimizar. Revisa el backend y los parámetros.') }
    finally { setCargando('') }
  }

  const exportar = async () => {
    setCargando('export')
    try { await downloadFile('/api/markowitz/export', params, 'markowitz_portafolio.xlsx') }
    catch { setError('No se pudo exportar el Excel.') }
    finally { setCargando('') }
  }

  return (
    <div>
      <h1 className="page-title">📊 Módulo 1 · Datos y Markowitz</h1>
      <p className="page-desc">
        Descarga precios, calcula retornos logarítmicos, el vector de retornos esperados (μ) y la matriz de
        covarianza (Σ). Resuelve con <strong>SLSQP</strong> los portafolios de <strong>máximo Sharpe</strong> y
        <strong> mínima varianza</strong>, y construye la <strong>frontera eficiente</strong> (Markowitz, 1952).
      </p>

      <TarjetaTeoria modulo="modulo1" />

      <HelpBox>
        <ul>
          <li><b>Cargar Datos</b>: descarga/carga los precios y muestra su calidad y correlación.</li>
          <li><b>Ejecutar Optimizador</b>: calcula la frontera y los portafolios óptimos.</li>
          <li>La <b>frontera eficiente</b> muestra el mínimo riesgo (eje X) para cada retorno (eje Y). La ⭐ es el máximo Sharpe.</li>
          <li>Pasa el cursor por el ícono ⓘ de cada métrica para ver su definición.</li>
        </ul>
      </HelpBox>

      {error && <ErrorBox mensaje={error} />}

      <div className="row" style={{ marginBottom: 20 }}>
        <button className="btn btn-azul" onClick={cargarDatos} disabled={!!cargando}>
          {cargando === 'datos' ? <span className="loader" /> : '📥'} Cargar Datos
        </button>
        <button className="btn btn-primario" onClick={optimizar} disabled={!!cargando}>
          {cargando === 'opt' ? <span className="loader" /> : '⚙️'} Ejecutar Optimizador
        </button>
        <button className="btn btn-outline" onClick={exportar} disabled={!!cargando || !mk}>
          {cargando === 'export' ? <span className="loader" /> : '⬇️'} Exportar Excel
        </button>
      </div>

      {/* ─── DATOS ─── */}
      {datos && (
        <Card title="Datos de mercado" subtitle={`Fuente: ${datos.fuente}`}>
          <div className="tabla-wrap">
            <table className="tabla">
              <thead>
                <tr><th>Empresa</th><th>Ticker</th><th>Bolsa</th><th>Registros</th>
                  <th>Precio ini.</th><th>Precio fin.</th><th>Variación</th></tr>
              </thead>
              <tbody>
                {datos.reporte.map((r) => (
                  <tr key={r.ticker}>
                    <td>{r.nombre}</td><td>{r.ticker}</td><td>{r.bolsa}</td>
                    <td>{r.registros.toLocaleString()}</td>
                    <td>${r.precio_inicial}</td><td>${r.precio_final}</td>
                    <td className={r.variacion_pct >= 0 ? 'pos' : 'neg'}>{r.variacion_pct}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="grid-2" style={{ marginTop: 16 }}>
            <Plot height={340}
              data={Object.entries(datos.series_normalizadas).map(([t, s]) => ({
                x: s.fechas, y: s.valores, type: 'scatter', mode: 'lines', name: t,
              }))}
              layout={{ title: { text: 'Evolución de precios (base 100)' }, yaxis: { title: { text: 'Índice' } } }} />
            <Plot height={340}
              data={[{
                z: datos.correlacion.valores, x: datos.correlacion.tickers, y: datos.correlacion.tickers,
                type: 'heatmap', colorscale: [[0, '#ffffff'], [1, '#1F3864']], zmin: 0, zmax: 1,
                showscale: true, hovertemplate: '%{x} · %{y}: %{z}<extra></extra>',
              }]}
              layout={{ title: { text: 'Matriz de correlación' } }} />
          </div>
        </Card>
      )}

      {cargando === 'opt' && !mk && <Spinner texto="Optimizando portafolio (SLSQP)…" />}

      {/* ─── RESULTADOS MARKOWITZ ─── */}
      {mk && (
        <>
          <div className="metrics" style={{ marginBottom: 20 }}>
            <Metric label="Ratio de Sharpe" value={num(mk.metricas.sharpe)} tono="buena" sub="máx. Sharpe" ayuda={g('sharpe')} />
            <Metric label="Ratio de Sortino" value={num(mk.metricas.sortino)} sub="riesgo a la baja" ayuda={g('sortino')} />
            <Metric label="Volatilidad" value={pct(mk.metricas.volatilidad)} sub="anualizada" ayuda={g('volatilidad')} />
            <Metric label="Retorno anual" value={pct(mk.metricas.retorno_anual)} ayuda={g('retorno_anual')} />
            <Metric label="Riqueza final" value={usd(mk.metricas.riqueza_final ?? 0)} sub={`de ${usd(params.capital)}`} />
            <Metric label="Máx. Drawdown" value={pct(mk.metricas.max_drawdown ?? 0)} tono="mala" ayuda={g('drawdown')} />
          </div>

          <div className="grid-2">
            <Card title="Frontera eficiente" subtitle="Riesgo (σ) vs. retorno esperado (μ) anualizados.">
              <Plot height={400}
                data={[
                  { x: mk.frontera.volatilidades, y: mk.frontera.retornos, type: 'scatter', mode: 'lines',
                    name: 'Frontera', line: { color: '#1F3864', width: 3 } },
                  { x: mk.individuales.volatilidades, y: mk.individuales.retornos, type: 'scatter', mode: 'text+markers',
                    name: 'Activos', text: mk.individuales.tickers, textposition: 'top center',
                    marker: { color: '#C5961A', size: 10 } },
                  { x: [mk.max_sharpe.volatilidad], y: [mk.max_sharpe.retorno], type: 'scatter', mode: 'markers',
                    name: 'Máx. Sharpe', marker: { color: '#800000', size: 16, symbol: 'star' } },
                  { x: [mk.min_varianza.volatilidad], y: [mk.min_varianza.retorno], type: 'scatter', mode: 'markers',
                    name: 'Mín. Varianza', marker: { color: '#2E7D6B', size: 14, symbol: 'diamond' } },
                ]}
                layout={{ xaxis: { title: { text: 'Volatilidad' }, tickformat: '.0%' },
                  yaxis: { title: { text: 'Retorno' }, tickformat: '.0%' }, legend: { orientation: 'h', y: -0.2 } }} />
            </Card>

            <Card title="Composición óptima (máx. Sharpe)" subtitle="Pesos del portafolio tangente.">
              <Plot height={400}
                data={[{
                  labels: Object.keys(mk.max_sharpe.pesos),
                  values: Object.values(mk.max_sharpe.pesos),
                  type: 'pie', hole: 0.45, textinfo: 'label+percent',
                  marker: { colors: ['#1F3864', '#800000', '#C5961A', '#2E7D6B', '#6A4C93'] },
                }]}
                layout={{ showlegend: true, legend: { orientation: 'h', y: -0.1 } }} />
            </Card>
          </div>

          <Card title={`Simulación de riqueza — Buy & Hold vs. Markowitz rebalanceado (${mk.riqueza.frecuencia})`}
            subtitle={`Capital inicial ${usd(params.capital)}.`}>
            <Plot height={380}
              data={[
                { x: mk.riqueza.buy_hold.fechas, y: mk.riqueza.buy_hold.valores, type: 'scatter', mode: 'lines',
                  name: 'Buy & Hold', line: { color: '#C5961A' } },
                { x: mk.riqueza.rebalanceo.fechas, y: mk.riqueza.rebalanceo.valores, type: 'scatter', mode: 'lines',
                  name: `Rebalanceo ${mk.riqueza.frecuencia}`, line: { color: '#1F3864' } },
              ]}
              layout={{ yaxis: { title: { text: 'Valor (USD)' }, tickformat: '$,.0f' }, legend: { orientation: 'h', y: -0.2 } }} />
          </Card>
        </>
      )}
    </div>
  )
}
