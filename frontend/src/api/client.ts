// Cliente HTTP tipado hacia el backend FastAPI.
import axios from 'axios'
import type {
  AppConfig,
  CompareResponse,
  ComplexityResponse,
  DataLoadResponse,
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
