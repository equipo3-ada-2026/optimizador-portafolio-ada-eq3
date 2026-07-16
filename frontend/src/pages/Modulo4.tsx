// Módulo 4 — Comparación cruzada: overlay de riqueza, barras de métricas,
// tabla resumen y ranking automático de todos los métodos.
import { useState } from 'react'
import Plot from '../components/Plot'
import { Card, Spinner, ErrorBox, HelpBox, pct, usd, num } from '../components/ui'
import { useParams } from '../context/ParamsContext'
import TarjetaTeoria from '../components/TarjetaTeoria'
import { runComparison, downloadFile } from '../api/client'
import type { CompareResponse } from '../api/types'

const COLORES = ['#C5961A', '#2E7D6B', '#6A4C93', '#1F3864', '#800000', '#0b7285']

export default function Modulo4() {
  const { params } = useParams()
  const [r, setR] = useState<CompareResponse | null>(null)
  const [cargando, setCargando] = useState<'' | 'run' | 'export'>('')
  const [error, setError] = useState('')

  const ejecutar = async () => {
    setError(''); setCargando('run')
    try { setR(await runComparison({ ...params, incluir_extra: true })) }
    catch { setError('Error al comparar. ¿Está el backend activo en :8000?') }
    finally { setCargando('') }
  }

  const exportar = async () => {
    setCargando('export')
    try { await downloadFile('/api/compare/export', { ...params, incluir_extra: true }, 'comparacion_metodos.xlsx') }
    catch { setError('No se pudo exportar el Excel.') }
    finally { setCargando('') }
  }

  const barras = (titulo: string, fmtY: string, valor: (m: CompareResponse['metodos'][0]) => number) =>
    r && (
      <Card title={titulo}>
        <Plot height={280}
          data={[{
            x: r.metodos.map((m) => m.nombre), y: r.metodos.map(valor), type: 'bar',
            marker: { color: r.metodos.map((_, i) => COLORES[i % COLORES.length]) },
          }]}
          layout={{ yaxis: { tickformat: fmtY }, xaxis: { tickangle: -15 }, margin: { b: 90 } }} />
      </Card>
    )

  return (
    <div>
      <h1 className="page-title">🏆 Módulo 4 · Comparación cruzada</h1>
      <p className="page-desc">
        Compara <strong>todos los métodos</strong> sobre la misma trayectoria y capital: Buy&Hold, Markowitz,
        NSGA-II (GA), DP Optimizado y Risk Parity. Curvas de riqueza superpuestas, métricas comparadas,
        tabla resumen y <strong>ranking automático</strong>.
      </p>

      <TarjetaTeoria modulo="modulo4" />

      <HelpBox>
        <ul>
          <li><b>Ejecutar comparación</b> corre todos los métodos sobre los mismos datos y los ordena por Sharpe.</li>
          <li>Compara la <b>riqueza superpuesta</b>, las barras por métrica y la tabla; el ganador se resalta arriba.</li>
          <li>Exporta todo a Excel con una hoja por método.</li>
        </ul>
      </HelpBox>

      {error && <ErrorBox mensaje={error} />}

      <div className="row" style={{ marginBottom: 20 }}>
        <button className="btn btn-primario" onClick={ejecutar} disabled={!!cargando}>
          {cargando === 'run' ? <span className="loader" /> : '🏁'} Ejecutar comparación
        </button>
        <button className="btn btn-outline" onClick={exportar} disabled={!!cargando || !r}>
          {cargando === 'export' ? <span className="loader" /> : '⬇️'} Exportar Excel
        </button>
      </div>

      {cargando === 'run' && !r && <Spinner texto="Ejecutando todos los métodos…" />}

      {r && (
        <>
          <Card>
            <div className="row" style={{ justifyContent: 'space-between' }}>
              <div>
                <div className="m-label">🏆 Mejor método (por Sharpe)</div>
                <div className="m-value" style={{ color: 'var(--granate)' }}>{r.ranking.ganador}</div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <div className="hint">Ranking por riqueza final:</div>
                <div>{r.ranking.por_riqueza.map((n, i) => <span key={n} className="badge" style={{ marginLeft: 6 }}>{i + 1}. {n}</span>)}</div>
              </div>
            </div>
          </Card>

          <Card title="Evolución de riqueza — todos los métodos" subtitle={`Capital ${usd(params.capital)}.`}>
            <Plot height={400}
              data={r.metodos.map((m, i) => ({
                x: r.fechas, y: m.serie, type: 'scatter', mode: 'lines', name: m.nombre,
                line: { color: COLORES[i % COLORES.length], width: m.tipo === 'dp' ? 3 : 2 },
              }))}
              layout={{ yaxis: { tickformat: '$,.0f' }, legend: { orientation: 'h', y: -0.2 } }} />
          </Card>

          <div className="grid-3">
            {barras('Ratio de Sharpe', '.2f', (m) => m.metricas.sharpe)}
            {barras('Riqueza final', '$,.0f', (m) => m.metricas.riqueza_final)}
            {barras('Máximo Drawdown', '.0%', (m) => m.metricas.max_drawdown)}
          </div>

          <Card title="Tabla resumen de métricas" subtitle="Todas las métricas por método.">
            <div className="tabla-wrap">
              <table className="tabla">
                <thead>
                  <tr><th>Método</th><th>Riqueza final</th><th>Ret. total</th><th>Ret. anual</th>
                    <th>Volatilidad</th><th>Sharpe</th><th>Sortino</th><th>VaR 95%</th><th>Máx. DD</th></tr>
                </thead>
                <tbody>
                  {r.metodos.map((m) => (
                    <tr key={m.nombre}>
                      <td>{m.nombre}</td>
                      <td>{usd(m.metricas.riqueza_final)}</td>
                      <td className={m.metricas.retorno_total >= 0 ? 'pos' : 'neg'}>{pct(m.metricas.retorno_total)}</td>
                      <td>{pct(m.metricas.retorno_anual)}</td>
                      <td>{pct(m.metricas.volatilidad)}</td>
                      <td><strong>{num(m.metricas.sharpe)}</strong></td>
                      <td>{num(m.metricas.sortino)}</td>
                      <td>{pct(m.metricas.var_95)}</td>
                      <td className="neg">{pct(m.metricas.max_drawdown)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}
    </div>
  )
}
