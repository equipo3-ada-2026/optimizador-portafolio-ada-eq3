// Página de inicio: descripción del sistema y de los módulos/algoritmos.
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Card, Stepper } from '../components/ui'
import { useParams } from '../context/ParamsContext'

const MODULOS = [
  { to: '/modulo1', icono: '📊', titulo: 'Módulo 1 · Datos y Markowitz',
    desc: 'Descarga de precios, retornos, μ y Σ. Frontera eficiente y portafolios de máximo Sharpe y mínima varianza (SLSQP).', tema: 'Media-Varianza' },
  { to: '/modulo2', icono: '🧬', titulo: 'Módulo 2 · NSGA-II (Algoritmo Genético)',
    desc: 'Optimización bi-objetivo (retorno vs. riesgo) con DEAP. Frente de Pareto animado, hypervolume e IGD.', tema: 'Algoritmos Genéticos' },
  { to: '/modulo3', icono: '♟️', titulo: 'Módulo 3 · Programación Dinámica',
    desc: 'Rebalanceo multiperiodo por inducción de Bellman con costos de transacción. Tabla DP animada y política óptima.', tema: 'Prog. Dinámica' },
  { to: '/modulo4', icono: '🏆', titulo: 'Módulo 4 · Comparación cruzada',
    desc: 'GA vs DP vs Markowitz vs Buy&Hold (+ algoritmos extra). Ranking automático y exportación a Excel.', tema: 'Integración' },
]

const EXTRAS = [
  { to: '/complejidad', icono: '⏱️', titulo: 'Análisis de Complejidad', desc: 'Tiempo de ejecución empírico vs. tamaño del problema — el enfoque propio de un curso de Análisis de Algoritmos.' },
  { to: '/asesor', icono: '🤖', titulo: 'Asesor IA', desc: 'Interpretación en lenguaje natural de los resultados y tesis de inversión, potenciado por IA.' },
]

export default function Home() {
  const { config } = useParams()
  const [verIntro, setVerIntro] = useState(() => localStorage.getItem('ocultarIntro') !== '1')
  const cerrarIntro = () => { setVerIntro(false); localStorage.setItem('ocultarIntro', '1') }

  return (
    <div>
      {verIntro && (
        <div className="onboarding">
          <button className="cerrar" onClick={cerrarIntro} aria-label="Cerrar">×</button>
          <span className="badge">👋 Bienvenido</span>
          <h2 style={{ marginTop: 8 }}>Optimiza un portafolio con algoritmos del curso</h2>
          <p>
            Configura los <b>datos del portafolio</b> en el panel superior de cada módulo y los <b>parámetros</b> de
            cada algoritmo en su propia vista. Cada módulo implementa un algoritmo de ADA de forma interactiva; en
            <Link to="/pasoapaso" style={{ color: '#e0b64a' }}> Ejecución paso a paso</Link> ves cómo corre el código
            en vivo, y en <Link to="/fundamentos" style={{ color: '#e0b64a' }}>Fundamentos</Link> las definiciones detalladas.
          </p>
          <Stepper pasos={['Cargar datos (M1)', 'Optimizar (M1–M3)', 'Comparar (M4)', 'Interpretar (Asesor IA)']} />
        </div>
      )}

      <div className="badge">Análisis y Diseño de Algoritmos · UNMSM-FISI · 2026-II</div>
      <h1 className="page-title" style={{ marginTop: 12 }}>{config?.proyecto ?? 'Ernesto Investing AI'}</h1>
      <p className="page-desc">
        {config?.subtitulo ?? 'Sistema Web de Optimización de Portafolio de Inversión Bursátil usando IA'}.
        Integra <strong>Algoritmos Genéticos</strong> y <strong>Programación Dinámica</strong> sobre 5 acciones
        mineras con operaciones en Perú (2015–2024), con datos de Yahoo Finance y capital de $100,000.
      </p>

      <Card title="Los 4 módulos del sistema"
        subtitle="Cada módulo implementa un algoritmo del curso y lo expone de forma interactiva.">
        <div className="grid-2">
          {MODULOS.map((m) => (
            <Link key={m.to} to={m.to} style={{ textDecoration: 'none' }}>
              <div className="card" style={{ margin: 0, height: '100%' }}>
                <div className="row" style={{ justifyContent: 'space-between' }}>
                  <h3 style={{ margin: 0 }}>{m.icono} {m.titulo}</h3>
                  <span className="badge">{m.tema}</span>
                </div>
                <p className="card-sub" style={{ marginTop: 8, marginBottom: 0 }}>{m.desc}</p>
              </div>
            </Link>
          ))}
        </div>
      </Card>

      <Card title="Valor agregado" subtitle="Lo que nos diferencia de una implementación estándar.">
        <div className="grid-2">
          {EXTRAS.map((m) => (
            <Link key={m.to} to={m.to} style={{ textDecoration: 'none' }}>
              <div className="card" style={{ margin: 0, height: '100%' }}>
                <h3 style={{ margin: 0 }}>{m.icono} {m.titulo}</h3>
                <p className="card-sub" style={{ marginTop: 8, marginBottom: 0 }}>{m.desc}</p>
              </div>
            </Link>
          ))}
        </div>
      </Card>
    </div>
  )
}
