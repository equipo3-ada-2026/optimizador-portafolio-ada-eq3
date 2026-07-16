// Ventana flotante con la definición DETALLADA de un algoritmo.
import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import Modal from './Modal'
import { ALGORITMOS } from '../data/algoritmos'

export default function ModalAlgoritmo({ algoritmoId, onClose }: { algoritmoId: string; onClose: () => void }) {
  const a = ALGORITMOS[algoritmoId]
  if (!a) return null

  const Seccion = ({ titulo, children }: { titulo: string; children: ReactNode }) => (
    <div style={{ marginBottom: 14 }}>
      <div style={{ fontWeight: 700, color: 'var(--granate)', fontSize: 13, textTransform: 'uppercase', letterSpacing: '.4px', marginBottom: 4 }}>{titulo}</div>
      {children}
    </div>
  )

  return (
    <Modal titulo={`${a.icono} ${a.nombre}`} onClose={onClose}>
      <div className="row" style={{ gap: 8, marginBottom: 12 }}>
        <span className="badge">{a.paradigma}</span>
        <span className="badge" style={{ background: 'var(--granate)', color: '#fff' }}>Complejidad {a.complejidad}</span>
      </div>
      <p style={{ fontSize: 14, fontStyle: 'italic', color: 'var(--texto-suave)' }}>{a.resumen}</p>

      <Seccion titulo="Definición">
        {a.definicion.map((p, i) => <p key={i} style={{ fontSize: 14, margin: '4px 0' }}>{p}</p>)}
      </Seccion>

      {a.formula && (
        <Seccion titulo="Formulación">
          <div className="modal-formula">{a.formula}</div>
        </Seccion>
      )}

      <Seccion titulo="Cómo funciona (paso a paso)">
        <ol style={{ fontSize: 14, margin: 0, paddingLeft: 20 }}>
          {a.pasos.map((p, i) => <li key={i} style={{ marginBottom: 4 }}>{p}</li>)}
        </ol>
      </Seccion>

      <Seccion titulo="Complejidad">
        <p style={{ fontSize: 14, margin: 0 }}><b>{a.complejidad}</b> — {a.complejidadNota}</p>
      </Seccion>

      <div className="grid-2">
        <Seccion titulo="Ventajas">
          <ul style={{ fontSize: 13, margin: 0, paddingLeft: 18 }}>{a.ventajas.map((v) => <li key={v}>{v}</li>)}</ul>
        </Seccion>
        <Seccion titulo="Limitaciones">
          <ul style={{ fontSize: 13, margin: 0, paddingLeft: 18 }}>{a.limitaciones.map((v) => <li key={v}>{v}</li>)}</ul>
        </Seccion>
      </div>

      <Seccion titulo="Referencia">
        <p style={{ fontSize: 12, color: 'var(--texto-suave)', margin: 0 }}>{a.referencia}</p>
      </Seccion>

      {a.modulo && (
        <Link to={a.modulo} onClick={onClose} className="btn btn-azul" style={{ marginTop: 6 }}>
          Ir al módulo →
        </Link>
      )}
    </Modal>
  )
}
