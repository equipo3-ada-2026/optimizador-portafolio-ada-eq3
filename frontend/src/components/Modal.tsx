// Ventana flotante (modal) reutilizable: overlay oscuro, cierre con Esc o clic fuera.
import { useEffect, type ReactNode } from 'react'

export default function Modal({ titulo, onClose, children, ancho = 720 }: {
  titulo?: string; onClose: () => void; children: ReactNode; ancho?: number
}) {
  useEffect(() => {
    const h = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', h)
    document.body.style.overflow = 'hidden'
    return () => { window.removeEventListener('keydown', h); document.body.style.overflow = '' }
  }, [onClose])

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-box" style={{ maxWidth: ancho }} onClick={(e) => e.stopPropagation()}
        role="dialog" aria-modal="true" aria-label={titulo}>
        <div className="modal-head">
          <h3>{titulo}</h3>
          <button className="modal-x" onClick={onClose} aria-label="Cerrar">×</button>
        </div>
        <div className="modal-body">{children}</div>
      </div>
    </div>
  )
}
