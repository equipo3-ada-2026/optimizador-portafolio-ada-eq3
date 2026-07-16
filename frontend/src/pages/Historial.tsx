// Historial de corridas guardadas (MongoDB Atlas o almacén JSON local).
import { useEffect, useState } from 'react'
import { Card, Spinner, ErrorBox } from '../components/ui'
import { listRuns, type Corrida } from '../api/client'

const MODULOS: Record<string, string> = {
  markowitz: '📊 Markowitz', nsga2: '🧬 NSGA-II', dp: '♟️ DP', comparacion: '🏆 Comparación',
}

export default function Historial() {
  const [corridas, setCorridas] = useState<Corrida[]>([])
  const [cargando, setCargando] = useState(true)
  const [error, setError] = useState('')

  const cargar = () => {
    setCargando(true); setError('')
    listRuns(50).then((r) => setCorridas(r.corridas))
      .catch(() => setError('No se pudo cargar el historial. ¿Backend activo en :8000?'))
      .finally(() => setCargando(false))
  }
  useEffect(cargar, [])

  const resumenTexto = (c: Corrida) => {
    const r = c.resumen as Record<string, number>
    if (r?.sharpe != null) return `Sharpe ${r.sharpe} · riqueza $${Number(r.riqueza_final ?? 0).toLocaleString()}`
    return Object.keys(c.resumen || {}).length ? 'Ver detalle' : '—'
  }

  return (
    <div>
      <h1 className="page-title">🗂️ Historial de corridas</h1>
      <p className="page-desc">
        Cada optimización se guarda automáticamente (en <strong>MongoDB Atlas</strong> si está configurado, o en
        un almacén local). Aquí puedes revisar las corridas recientes.
      </p>

      {error && <ErrorBox mensaje={error} />}

      <div className="row" style={{ marginBottom: 16 }}>
        <button className="btn btn-outline" onClick={cargar} disabled={cargando}>🔄 Actualizar</button>
        <span className="hint">{corridas.length} corrida(s)</span>
      </div>

      {cargando && <Spinner texto="Cargando historial…" />}

      {!cargando && corridas.length === 0 && !error && (
        <Card><div className="spinner-box">Aún no hay corridas. Ejecuta cualquier módulo para registrar una.</div></Card>
      )}

      {!cargando && corridas.length > 0 && (
        <Card>
          <div className="tabla-wrap">
            <table className="tabla">
              <thead><tr><th>Fecha</th><th>Módulo</th><th>Resumen</th><th>ID</th></tr></thead>
              <tbody>
                {corridas.map((c) => (
                  <tr key={c.id}>
                    <td>{new Date(c.creado).toLocaleString('es-PE')}</td>
                    <td>{MODULOS[c.modulo] ?? c.modulo}</td>
                    <td>{resumenTexto(c)}</td>
                    <td style={{ fontFamily: 'monospace', color: 'var(--texto-suave)' }}>{c.id}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  )
}
