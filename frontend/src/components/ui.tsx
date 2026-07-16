// Componentes de interfaz reutilizables (tarjetas, métricas, spinner, disclaimer).
import type { ReactNode } from 'react'

export function Card({ title, subtitle, children, right }: {
  title?: string; subtitle?: string; children: ReactNode; right?: ReactNode
}) {
  return (
    <div className="card">
      {(title || right) && (
        <div className="row" style={{ justifyContent: 'space-between', alignItems: 'flex-start' }}>
          <div>
            {title && <h3>{title}</h3>}
            {subtitle && <div className="card-sub">{subtitle}</div>}
          </div>
          {right}
        </div>
      )}
      {children}
    </div>
  )
}

export function Metric({ label, value, sub, tono, ayuda }: {
  label: string; value: string | number; sub?: string; tono?: 'buena' | 'mala'; ayuda?: string
}) {
  return (
    <div className={`metric ${tono ?? ''}`}>
      <div className="m-label">{label}{ayuda && <Info texto={ayuda} />}</div>
      <div className="m-value">{value}</div>
      {sub && <div className="m-sub">{sub}</div>}
    </div>
  )
}

// Icono ⓘ con explicación en hover/focus (accesible).
export function Info({ texto }: { texto: string }) {
  return (
    <span className="tip" tabIndex={0} role="note" aria-label={texto}>
      <span className="tip-ico">ⓘ</span>
      <span className="tip-bubble">{texto}</span>
    </span>
  )
}

// Caja de ayuda colapsable por sección.
export function HelpBox({ titulo = '¿Cómo funciona esta sección?', children }: {
  titulo?: string; children: ReactNode
}) {
  return (
    <details className="helpbox">
      <summary>💡 {titulo}</summary>
      <div className="helpbox-body">{children}</div>
    </details>
  )
}

// Indicador de pasos del flujo recomendado.
export function Stepper({ pasos, activo }: { pasos: string[]; activo?: number }) {
  return (
    <div className="stepper">
      {pasos.map((p, i) => (
        <div key={p} className={`step ${activo != null && i <= activo ? 'on' : ''}`}>
          <span className="step-n">{i + 1}</span>{p}
          {i < pasos.length - 1 && <span className="step-arrow">→</span>}
        </div>
      ))}
    </div>
  )
}

export function Spinner({ texto = 'Calculando…' }: { texto?: string }) {
  return <div className="spinner-box"><span className="loader" /> {texto}</div>
}

export function ErrorBox({ mensaje }: { mensaje: string }) {
  return <div className="error-box">⚠️ {mensaje}</div>
}

export function Disclaimer({ texto }: { texto: string }) {
  return <div className="disclaimer">{texto}</div>
}

// Formateadores
export const pct = (x: number, d = 2) => `${(x * 100).toFixed(d)}%`
export const usd = (x: number) =>
  x.toLocaleString('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 })
export const num = (x: number, d = 2) => x.toFixed(d)
