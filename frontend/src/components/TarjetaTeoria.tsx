// Tarjeta "Fundamento" que resume la teoría ADA de un módulo (paradigma, definición
// y complejidad), enlazando a la página de Fundamentos.
import { Link } from 'react-router-dom'
import { TEORIA_MODULO } from '../data/fundamentos'

export default function TarjetaTeoria({ modulo }: { modulo: keyof typeof TEORIA_MODULO }) {
  const t = TEORIA_MODULO[modulo]
  if (!t) return null
  return (
    <div style={{
      background: 'linear-gradient(180deg,#f7f9fd,#eef2fb)', border: '1px solid var(--borde)',
      borderLeft: '4px solid var(--azul)', borderRadius: 10, padding: '12px 16px', marginBottom: 20,
    }}>
      <div className="row" style={{ justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div style={{ fontWeight: 700, color: 'var(--azul)' }}>📚 Fundamento — {t.paradigma}</div>
        <span className="badge" style={{ background: 'var(--granate)', color: '#fff' }}>Complejidad {t.complejidad}</span>
      </div>
      <div style={{ fontSize: 14, marginTop: 6 }}>{t.definicion}</div>
      <Link to="/fundamentos" style={{ fontSize: 12 }}>Ver definiciones formales en Fundamentos →</Link>
    </div>
  )
}
