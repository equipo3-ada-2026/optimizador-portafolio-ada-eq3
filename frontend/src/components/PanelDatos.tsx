// Panel de "Datos del portafolio": vista aparte (colapsable) para configurar los
// datos comunes a todos los módulos (tickers, fechas, capital, rebalanceo, fuente).
import { useState } from 'react'
import { useParams } from '../context/ParamsContext'
import { usd } from './ui'

export default function PanelDatos() {
  const { params, setParams } = useParams()
  const [abierto, setAbierto] = useState(false)

  const resumen = `${params.tickers.length} activos · ${params.inicio} → ${params.fin} · ${usd(params.capital)} · ${params.rebalanceo}${params.use_live ? ' · datos en vivo' : ''}`

  return (
    <div className="panel-datos">
      <div className="pd-head" onClick={() => setAbierto((v) => !v)}>
        <div>
          <span className="pd-titulo">🗂️ Datos del portafolio</span>
          <span className="pd-resumen">{resumen}</span>
        </div>
        <button className="btn btn-outline" style={{ fontSize: 13, padding: '6px 12px' }}>
          {abierto ? '▲ Cerrar' : '▼ Editar datos'}
        </button>
      </div>

      {abierto && (
        <div className="pd-body">
          <div className="campo-x">
            <label>Tickers (separados por coma)</label>
            <input value={params.tickers.join(', ')}
              onChange={(e) => setParams({ tickers: e.target.value.split(',').map((s) => s.trim()).filter(Boolean) })} />
          </div>
          <div className="campo-x">
            <label>Fecha inicio</label>
            <input type="date" value={params.inicio} onChange={(e) => setParams({ inicio: e.target.value })} />
          </div>
          <div className="campo-x">
            <label>Fecha fin</label>
            <input type="date" value={params.fin} onChange={(e) => setParams({ fin: e.target.value })} />
          </div>
          <div className="campo-x">
            <label>Capital inicial (USD)</label>
            <input type="number" value={params.capital} onChange={(e) => setParams({ capital: Number(e.target.value) })} />
          </div>
          <div className="campo-x">
            <label>Frecuencia de rebalanceo</label>
            <select value={params.rebalanceo} onChange={(e) => setParams({ rebalanceo: e.target.value })}>
              {['Semanal', 'Mensual', 'Trimestral'].map((f) => <option key={f}>{f}</option>)}
            </select>
          </div>
          <div className="campo-x check-x">
            <input id="live2" type="checkbox" checked={params.use_live}
              onChange={(e) => setParams({ use_live: e.target.checked })} />
            <label htmlFor="live2">Usar datos en vivo (Yahoo Finance)</label>
          </div>
        </div>
      )}
    </div>
  )
}
