// Fundamentos de ADA: definiciones detalladas de los algoritmos (con ventana
// flotante) y glosario formal de conceptos del curso, enlazado a los módulos.
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Card } from '../components/ui'
import ModalAlgoritmo from '../components/ModalAlgoritmo'
import { ALGORITMOS } from '../data/algoritmos'
import { SECCIONES } from '../data/fundamentos'

export default function Fundamentos() {
  const [sel, setSel] = useState<string | null>(null)
  const algos = Object.values(ALGORITMOS)

  return (
    <div>
      <h1 className="page-title">📚 Fundamentos de ADA</h1>
      <p className="page-desc">
        Definiciones de los conceptos del curso <strong>Análisis y Diseño de Algoritmos</strong> que sustentan el
        sistema. Haz clic en <strong>«Ver definición»</strong> de cualquier algoritmo para abrir su ficha detallada
        (definición, formulación, pasos, complejidad, ventajas y referencia).
      </p>

      {/* ─── Algoritmos: fichas con ventana flotante ─── */}
      <Card title="Algoritmos del sistema" subtitle="Cada ficha explica el algoritmo en detalle.">
        <div className="grid-3">
          {algos.map((a) => (
            <div key={a.id} className="algo-card">
              <div style={{ fontWeight: 700, color: 'var(--azul)' }}>{a.icono} {a.nombre}</div>
              <div className="badge" style={{ margin: '6px 0' }}>{a.paradigma}</div>
              <div style={{ fontSize: 13, color: 'var(--texto-suave)', flex: 1 }}>{a.resumen}</div>
              <div className="row" style={{ justifyContent: 'space-between', marginTop: 10 }}>
                <span className="badge" style={{ background: 'var(--granate)', color: '#fff' }}>{a.complejidad}</span>
                <button className="btn btn-primario" style={{ fontSize: 12, padding: '6px 12px' }}
                  onClick={() => setSel(a.id)}>📖 Ver definición</button>
              </div>
            </div>
          ))}
        </div>
      </Card>

      {/* ─── Glosario de conceptos ─── */}
      <div className="row" style={{ gap: 8, margin: '4px 0 16px' }}>
        {SECCIONES.map((s) => (
          <a key={s.id} href={`#${s.id}`} className="badge" style={{ textDecoration: 'none' }}>{s.icono} {s.titulo}</a>
        ))}
      </div>

      {SECCIONES.map((s) => (
        <Card key={s.id} title={`${s.icono} ${s.titulo}`}>
          <div id={s.id} style={{ display: 'grid', gap: 12 }}>
            {s.items.map((it) => (
              <div key={it.termino} style={{ borderLeft: '3px solid var(--dorado)', paddingLeft: 12 }}>
                <div style={{ fontWeight: 700, color: 'var(--azul)' }}>
                  {it.termino}
                  {it.modulo && <Link to={it.modulo} style={{ marginLeft: 8, fontSize: 12, fontWeight: 500 }}>→ ver módulo</Link>}
                </div>
                <div style={{ color: 'var(--texto)', fontSize: 14, marginTop: 2 }}>{it.definicion}</div>
              </div>
            ))}
          </div>
        </Card>
      ))}

      {sel && <ModalAlgoritmo algoritmoId={sel} onClose={() => setSel(null)} />}
    </div>
  )
}
