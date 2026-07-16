// Backtesting out-of-sample + generación de reporte PDF profesional.
import { useState } from 'react'
import Plot from '../components/Plot'
import { Card, Spinner, ErrorBox, pct, num } from '../components/ui'
import { useParams } from '../context/ParamsContext'
import { runBacktest, downloadFile } from '../api/client'
import type { BacktestResponse } from '../api/types'

export default function Reporte() {
  const { params } = useParams()
  const [r, setR] = useState<BacktestResponse | null>(null)
  const [cargando, setCargando] = useState<'' | 'bt' | 'pdf'>('')
  const [error, setError] = useState('')

  const backtest = async () => {
    setError(''); setCargando('bt')
    try { setR(await runBacktest(params)) }
    catch { setError('Error al ejecutar el backtesting. ¿Backend activo en :8000?') }
    finally { setCargando('') }
  }

  const pdf = async () => {
    setCargando('pdf')
    try { await downloadFile('/api/report/pdf', { ...params, incluir_extra: true }, 'reporte_ernesto_investing_ai.pdf') }
    catch { setError('No se pudo generar el PDF.') }
    finally { setCargando('') }
  }

  const filaMetrica = (label: string, campo: keyof BacktestResponse['in_sample'], esPct = true) => r && (
    <tr>
      <td>{label}</td>
      <td>{esPct ? pct(r.in_sample[campo]) : num(r.in_sample[campo])}</td>
      <td>{esPct ? pct(r.out_sample[campo]) : num(r.out_sample[campo])}</td>
    </tr>
  )

  return (
    <div>
      <h1 className="page-title">📄 Backtesting & Reporte PDF</h1>
      <p className="page-desc">
        Evalúa la <strong>generalización</strong> del portafolio óptimo: se optimiza in-sample y se prueba
        out-of-sample (datos no vistos), con métricas de riesgo avanzadas (VaR, CVaR, drawdown). Descarga un
        <strong> informe PDF profesional</strong> con la comparación y el backtest.
      </p>

      {error && <ErrorBox mensaje={error} />}

      <div className="row" style={{ marginBottom: 20 }}>
        <button className="btn btn-primario" onClick={backtest} disabled={!!cargando}>
          {cargando === 'bt' ? <span className="loader" /> : '🔍'} Ejecutar backtesting
        </button>
        <button className="btn btn-azul" onClick={pdf} disabled={!!cargando}>
          {cargando === 'pdf' ? <span className="loader" /> : '📄'} Descargar reporte PDF
        </button>
      </div>

      {cargando === 'bt' && !r && <Spinner texto="Ejecutando backtesting…" />}

      {r && (
        <>
          <div className="metrics" style={{ marginBottom: 20 }}>
            <div className="metric buena"><div className="m-label">Sharpe in-sample</div><div className="m-value">{num(r.in_sample.sharpe)}</div></div>
            <div className="metric mala"><div className="m-label">Sharpe out-of-sample</div><div className="m-value">{num(r.out_sample.sharpe)}</div><div className="m-sub">datos no vistos</div></div>
            <div className="metric"><div className="m-label">Fecha de corte</div><div className="m-value" style={{ fontSize: 18 }}>{r.fecha_corte}</div><div className="m-sub">{Math.round(r.fraccion_train * 100)}% entrenamiento</div></div>
          </div>

          <Card title="Evolución de riqueza — entrenamiento vs. prueba" subtitle={`Corte en ${r.fecha_corte}.`}>
            <Plot height={360}
              data={[
                { x: r.serie_train.fechas, y: r.serie_train.valores, type: 'scatter', mode: 'lines',
                  name: 'In-sample (train)', line: { color: '#1F3864' } },
                { x: r.serie_test.fechas, y: r.serie_test.valores, type: 'scatter', mode: 'lines',
                  name: 'Out-of-sample (test)', line: { color: '#800000' } },
              ]}
              layout={{ yaxis: { tickformat: '$,.0f' }, legend: { orientation: 'h', y: -0.2 } }} />
          </Card>

          <Card title="Métricas: in-sample vs. out-of-sample" subtitle="El deterioro fuera de muestra es normal y esperable.">
            <div className="tabla-wrap">
              <table className="tabla">
                <thead><tr><th>Métrica</th><th>In-sample</th><th>Out-of-sample</th></tr></thead>
                <tbody>
                  {filaMetrica('Retorno anual', 'retorno_anual')}
                  {filaMetrica('Volatilidad', 'volatilidad')}
                  {filaMetrica('Sharpe', 'sharpe', false)}
                  {filaMetrica('Sortino', 'sortino', false)}
                  {filaMetrica('VaR 95%', 'var_95')}
                  {filaMetrica('CVaR 95%', 'cvar_95')}
                  {filaMetrica('Máx. drawdown', 'max_drawdown')}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}
    </div>
  )
}
