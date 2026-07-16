// Tarjeta "Fundamento" que resume la teoría ADA de un módulo (paradigma, definición
// y complejidad), con un botón que abre la ventana flotante con la definición completa.
import { useState } from 'react'
import { TEORIA_MODULO } from '../data/fundamentos'
import { MODULO_ALGORITMO } from '../data/algoritmos'
import ModalAlgoritmo from './ModalAlgoritmo'

export default function TarjetaTeoria({ modulo }: { modulo: keyof typeof TEORIA_MODULO }) {
  const t = TEORIA_MODULO[modulo]
  const [abierto, setAbierto] = useState(false)
  const algoritmoId = MODULO_ALGORITMO[modulo]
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
      {algoritmoId && (
        <button className="btn btn-outline" style={{ marginTop: 10, fontSize: 13, padding: '7px 12px' }}
          onClick={() => setAbierto(true)}>
          📖 Ver definición completa
        </button>
      )}
      {abierto && algoritmoId && <ModalAlgoritmo algoritmoId={algoritmoId} onClose={() => setAbierto(false)} />}
    </div>
  )
}
