// Asesor IA: interpreta los resultados de la optimización en lenguaje natural
// (Google Gemini con fallback determinista) y responde consultas del usuario.
import { useRef, useState } from 'react'
import { Card, Spinner, ErrorBox } from '../components/ui'
import { useParams } from '../context/ParamsContext'
import { getAdvisorContext, askAdvisor } from '../api/client'

interface Mensaje { rol: 'ia' | 'usuario'; texto: string; fuente?: string }

const SUGERENCIAS = [
  '¿Por qué recomiendas ese portafolio?',
  '¿Qué significa el ratio de Sharpe?',
  '¿Cuál método tiene menor riesgo?',
  '¿Conviene diversificar más?',
]

export default function Asesor() {
  const { params } = useParams()
  const [contexto, setContexto] = useState<Record<string, unknown> | null>(null)
  const [mensajes, setMensajes] = useState<Mensaje[]>([])
  const [fuente, setFuente] = useState('')
  const [cargando, setCargando] = useState<'' | 'ctx' | 'ask'>('')
  const [error, setError] = useState('')
  const inputRef = useRef<HTMLInputElement | null>(null)

  const analizar = async () => {
    setError(''); setCargando('ctx'); setMensajes([])
    try {
      const r = await getAdvisorContext(params)
      setContexto(r.contexto); setFuente(r.fuente)
      setMensajes([{ rol: 'ia', texto: r.resumen, fuente: r.fuente }])
    } catch { setError('No se pudo generar el análisis. ¿Está el backend activo en :8000?') }
    finally { setCargando('') }
  }

  const preguntar = async (texto: string) => {
    if (!texto.trim() || !contexto) return
    setMensajes((m) => [...m, { rol: 'usuario', texto }])
    setCargando('ask')
    try {
      const r = await askAdvisor({ ...params, pregunta: texto, contexto })
      setMensajes((m) => [...m, { rol: 'ia', texto: r.respuesta, fuente: r.fuente }])
    } catch { setError('No se pudo obtener respuesta del asesor.') }
    finally { setCargando('') }
  }

  const enviar = () => {
    const v = inputRef.current?.value ?? ''
    if (inputRef.current) inputRef.current.value = ''
    preguntar(v)
  }

  return (
    <div>
      <h1 className="page-title">🤖 Asesor IA</h1>
      <p className="page-desc">
        Interpreta los resultados de la optimización en lenguaje natural y responde tus consultas.
        Potenciado por <strong>Google Gemini</strong> (con un modo determinista de respaldo si no hay clave API).
      </p>

      {error && <ErrorBox mensaje={error} />}

      <div className="row" style={{ marginBottom: 18 }}>
        <button className="btn btn-primario" onClick={analizar} disabled={!!cargando}>
          {cargando === 'ctx' ? <span className="loader" /> : '✨'} Analizar mi portafolio
        </button>
        {fuente && <span className="badge">Fuente: {fuente === 'gemini' ? '🌐 Gemini' : '📋 Plantilla (sin API key)'}</span>}
      </div>

      {cargando === 'ctx' && !contexto && <Spinner texto="Analizando resultados…" />}

      {contexto && (
        <>
          <Card title="Conversación">
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {mensajes.map((m, i) => (
                <div key={i} style={{
                  alignSelf: m.rol === 'usuario' ? 'flex-end' : 'flex-start',
                  maxWidth: '85%', background: m.rol === 'usuario' ? 'var(--azul)' : '#f2f5fb',
                  color: m.rol === 'usuario' ? '#fff' : 'var(--texto)',
                  borderRadius: 12, padding: '10px 14px', whiteSpace: 'pre-wrap', lineHeight: 1.5, fontSize: 14,
                }}>
                  {m.rol === 'ia' && <div style={{ fontWeight: 700, color: 'var(--granate)', marginBottom: 4 }}>Asesor</div>}
                  {m.texto}
                </div>
              ))}
              {cargando === 'ask' && <div className="spinner-box" style={{ justifyContent: 'flex-start' }}><span className="loader" /> pensando…</div>}
            </div>
          </Card>

          <div className="row" style={{ marginBottom: 12 }}>
            {SUGERENCIAS.map((s) => (
              <button key={s} className="btn btn-outline" style={{ fontSize: 13 }} disabled={!!cargando}
                onClick={() => preguntar(s)}>{s}</button>
            ))}
          </div>

          <div className="row">
            <input ref={inputRef} placeholder="Escribe tu pregunta…" style={{ flex: 1, padding: '11px 14px', borderRadius: 9, border: '1px solid var(--borde)' }}
              onKeyDown={(e) => { if (e.key === 'Enter') enviar() }} />
            <button className="btn btn-azul" onClick={enviar} disabled={!!cargando}>Enviar</button>
          </div>
        </>
      )}
    </div>
  )
}
