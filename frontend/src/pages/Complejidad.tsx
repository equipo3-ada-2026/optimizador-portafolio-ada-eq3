// Análisis de complejidad empírica: tiempo de ejecución vs. tamaño del problema,
// con el orden de complejidad Big-O ajustado (enfoque de un curso de ADA).
import { useState } from 'react'
import Plot from '../components/Plot'
import { Card, Spinner, ErrorBox } from '../components/ui'
import { useParams } from '../context/ParamsContext'
import { runComplexity } from '../api/client'
import type { ComplexityResponse } from '../api/types'

export default function Complejidad() {
  const { params } = useParams()
  const [r, setR] = useState<ComplexityResponse | null>(null)
  const [cargando, setCargando] = useState(false)
  const [error, setError] = useState('')

  const analizar = async () => {
    setError(''); setCargando(true)
    try { setR(await runComplexity(params)) }
    catch { setError('Error al analizar la complejidad. ¿Está el backend activo en :8000?') }
    finally { setCargando(false) }
  }

  return (
    <div>
      <h1 className="page-title">⏱️ Análisis de complejidad</h1>
      <p className="page-desc">
        Medimos el <strong>tiempo de ejecución</strong> de cada algoritmo al variar el tamaño del problema y
        ajustamos empíricamente su <strong>orden de complejidad</strong> (Big-O), comparando el ajuste de
        potencia (log-log) con el exponencial (semi-log). Es el enfoque propio de un curso de <em>Análisis</em>
        de Algoritmos.
      </p>

      {error && <ErrorBox mensaje={error} />}

      <div className="row" style={{ marginBottom: 20 }}>
        <button className="btn btn-primario" onClick={analizar} disabled={cargando}>
          {cargando ? <span className="loader" /> : '⏱️'} Ejecutar benchmark
        </button>
        <span className="hint">Mide Markowitz, NSGA-II, DP y Branch & Bound a distintos tamaños.</span>
      </div>

      {cargando && !r && <Spinner texto="Midiendo tiempos de ejecución…" />}

      {r && (
        <div className="grid-2">
          {r.analisis.map((a) => (
            <Card key={a.algoritmo} title={a.algoritmo}
              subtitle={`Variable: ${a.variable}`}
              right={<span className="badge" style={{ background: 'var(--azul)', color: '#fff' }}>{a.ajuste.modelo}</span>}>
              <Plot height={300}
                data={[
                  { x: a.sizes, y: a.times, type: 'scatter', mode: 'markers', name: 'Medido',
                    marker: { color: '#800000', size: 9 } },
                  { x: a.sizes, y: a.ajuste.curva, type: 'scatter', mode: 'lines', name: 'Ajuste',
                    line: { color: '#1F3864', dash: 'dash' } },
                ]}
                layout={{ xaxis: { title: { text: a.variable } }, yaxis: { title: { text: 'Tiempo (s)' } },
                  legend: { orientation: 'h', y: -0.25 } }} />
              <div className="hint" style={{ marginTop: 8 }}>
                <strong>Empírico:</strong> {a.ajuste.modelo}
                {a.ajuste.exponente != null && <> · p={a.ajuste.exponente}</>} · R²={a.ajuste.r2}
              </div>
              {a.teorica && (
                <div style={{ marginTop: 8, padding: '8px 10px', background: '#f2f5fb', borderRadius: 8, fontSize: 12 }}>
                  <strong style={{ color: 'var(--granate)' }}>Teórico: {a.teorica.notacion}</strong>
                  <div style={{ color: 'var(--texto-suave)', marginTop: 2 }}>{a.teorica.justificacion}</div>
                </div>
              )}
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
