// Modelo de Datos: renderiza el diccionario de datos (entidades, campos, catálogo)
// servido por GET /api/schema/diccionario. Cumple el requisito de "diccionario de datos".
import { useEffect, useState } from 'react'
import { Card, Spinner, ErrorBox } from '../components/ui'
import { getDiccionario } from '../api/client'
import type { DiccionarioResponse } from '../api/types'

export default function ModeloDatos() {
  const [d, setD] = useState<DiccionarioResponse | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    getDiccionario().then(setD).catch(() => setError('No se pudo cargar el diccionario. ¿Backend activo en :8000?'))
  }, [])

  return (
    <div>
      <h1 className="page-title">🗃️ Modelo de Datos</h1>
      <p className="page-desc">
        Diccionario de datos del sistema: el documento de MongoDB (colección <code>runs</code>), las estructuras de
        mercado, el catálogo de empresas y los contratos JSON de la API. Ver también el diagrama de datos en
        <code> docs/modelo_datos.wsd</code> (PlantUML).
      </p>

      {error && <ErrorBox mensaje={error} />}
      {!d && !error && <Spinner texto="Cargando diccionario de datos…" />}

      {d && (
        <>
          {d.entidades.map((ent) => (
            <Card key={ent.nombre} title={ent.nombre} subtitle={`${ent.tipo} — ${ent.descripcion}`}>
              <div className="tabla-wrap">
                <table className="tabla">
                  <thead><tr><th>Campo</th><th>Tipo</th><th>Descripción</th><th>Ejemplo</th></tr></thead>
                  <tbody>
                    {ent.campos.map((c) => (
                      <tr key={c.nombre}>
                        <td style={{ fontFamily: 'monospace', color: 'var(--azul)' }}>{c.nombre}</td>
                        <td>{c.tipo}</td>
                        <td>{c.descripcion}</td>
                        <td style={{ color: 'var(--texto-suave)' }}>{c.ejemplo}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          ))}

          <Card title="Catálogo de empresas" subtitle="Universo de activos (metadatos).">
            <div className="tabla-wrap">
              <table className="tabla">
                <thead><tr><th>Ticker</th><th>Nombre</th><th>Sector</th><th>Bolsa</th><th>Descripción</th></tr></thead>
                <tbody>
                  {d.catalogo_empresas.map((e) => (
                    <tr key={e.ticker}>
                      <td style={{ fontFamily: 'monospace' }}>{e.ticker}</td>
                      <td>{e.nombre_completo}</td>
                      <td>{e.sector}</td>
                      <td>{e.bolsa}</td>
                      <td style={{ color: 'var(--texto-suave)' }}>{e.descripcion}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}
    </div>
  )
}
