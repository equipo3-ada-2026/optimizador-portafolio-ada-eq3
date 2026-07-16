// Página temporal para módulos aún en construcción (se reemplazan en hitos M2–M5).
import { Card } from '../components/ui'

export default function Placeholder({ titulo, desc }: { titulo: string; desc: string }) {
  return (
    <div>
      <h1 className="page-title">{titulo}</h1>
      <p className="page-desc">{desc}</p>
      <Card>
        <div className="spinner-box">🚧 Módulo en construcción — se habilita en el siguiente hito del proyecto.</div>
      </Card>
    </div>
  )
}
