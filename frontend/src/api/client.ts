// Cliente HTTP tipado hacia el backend FastAPI.
import axios from 'axios'
import type {
  AppConfig,
  BacktestResponse,
  CompareResponse,
  ComplexityResponse,
  DataLoadResponse,
  DiccionarioResponse,
  DPResponse,
  MarkowitzResponse,
  NSGA2Response,
  SidebarParams,
} from './types'

// En dev, VITE_API_URL vacío => usa el proxy de Vite (/api -> localhost:8000).
// En prod, VITE_API_URL apunta al backend desplegado (Render, etc.).
const baseURL = import.meta.env.VITE_API_URL ?? ''

// Base para EventSource (SSE) y descargas directas. En dev queda '' (proxy de Vite).
export const API_BASE = baseURL

export const http = axios.create({ baseURL, timeout: 120000 })

export async function getConfig(): Promise<AppConfig> {
  const { data } = await http.get('/api/config')
  return data
}

export async function loadData(p: Partial<SidebarParams>): Promise<DataLoadResponse> {
  const { data } = await http.post('/api/data/load', p)
  return data
}

export async function optimizeMarkowitz(p: Partial<SidebarParams> & { guardar?: boolean }): Promise<MarkowitzResponse> {
  const { data } = await http.post('/api/markowitz/optimize', p)
  return data
}

export async function optimizeNSGA2(p: Partial<SidebarParams> & { guardar?: boolean }): Promise<NSGA2Response> {
  const { data } = await http.post('/api/nsga2/optimize', p)
  return data
}

export async function optimizeDP(p: Partial<SidebarParams> & { guardar?: boolean }): Promise<DPResponse> {
  const { data } = await http.post('/api/dp/optimize', p)
  return data
}

export async function runComparison(p: Partial<SidebarParams> & { incluir_extra?: boolean }): Promise<CompareResponse> {
  const { data } = await http.post('/api/compare/run', p)
  return data
}

export async function runComplexity(p: Partial<SidebarParams>): Promise<ComplexityResponse> {
  const { data } = await http.post('/api/complexity/run', p)
  return data
}

export interface AdvisorContext { contexto: Record<string, unknown>; resumen: string; fuente: string; modelo: string | null }
export interface AdvisorAnswer { respuesta: string; fuente: string; modelo: string | null }

export async function getAdvisorContext(p: Partial<SidebarParams>): Promise<AdvisorContext> {
  const { data } = await http.post('/api/advisor/context', p)
  return data
}

export async function askAdvisor(p: Partial<SidebarParams> & { pregunta: string; contexto: Record<string, unknown> }): Promise<AdvisorAnswer> {
  const { data } = await http.post('/api/advisor/ask', p)
  return data
}

export async function runBacktest(p: Partial<SidebarParams>): Promise<BacktestResponse> {
  const { data } = await http.post('/api/backtest/run', p)
  return data
}

export async function getDiccionario(): Promise<DiccionarioResponse> {
  const { data } = await http.get('/api/schema/diccionario')
  return data
}

export interface Corrida {
  id: string; creado: string; modulo: string
  parametros: Record<string, unknown>; resumen: Record<string, unknown>
}

export async function listRuns(limite = 50): Promise<{ corridas: Corrida[] }> {
  const { data } = await http.get(`/api/runs?limite=${limite}`)
  return data
}

// Descarga un archivo (Excel/PDF) devuelto por un endpoint POST.
export async function downloadFile(path: string, body: unknown, filename: string): Promise<void> {
  const res = await http.post(path, body, { responseType: 'blob' })
  const url = window.URL.createObjectURL(new Blob([res.data]))
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
  window.URL.revokeObjectURL(url)
}
