// Fundamentos de ADA: glosario formal de conceptos del curso (notación asintótica,
// paradigmas, DP/Bellman, genéticos/Pareto, metaheurísticas), enlazados a los módulos.
import { Link } from 'react-router-dom'
import { Card } from '../components/ui'
import { SECCIONES } from '../data/fundamentos'

export default function Fundamentos() {
  return (
    <div>
      <h1 className="page-title">📚 Fundamentos de ADA</h1>
      <p className="page-desc">
        Definiciones formales de los conceptos del curso <strong>Análisis y Diseño de Algoritmos</strong> que
        sustentan este sistema: notación asintótica, paradigmas de diseño, programación dinámica, algoritmos
        genéticos y metaheurísticas. Cada concepto enlaza al módulo donde se aplica.
      </p>

      <div className="row" style={{ gap: 8, marginBottom: 18 }}>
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
    </div>
  )
}
