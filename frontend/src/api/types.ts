// Tipos compartidos con el backend (contratos de la API).

export interface SidebarParams {
  tickers: string[]
  inicio: string
  fin: string
  capital: number
  use_live: boolean
  rebalanceo: string
  // NSGA-II
  poblacion: number
  generaciones: number
  prob_cruce: number
  prob_mutacion: number
  // DP
  costo_transaccion: number
  horizonte: number
  paso_grilla: number
}

export interface AppConfig {
  proyecto: string
  subtitulo: string
  disclaimer: string
  tickers_default: string[]
  fecha_inicio: string
  fecha_fin: string
  capital_inicial: number
  params: Record<string, { default: number; min: number; max: number; step: number }>
  frecuencias: string[]
  frecuencia_default: string
}

export interface Serie {
  fechas: string[]
  valores: number[]
}

export interface ReporteFila {
  ticker: string
  nombre: string
  sector: string
  bolsa: string
  registros: number
  fecha_inicio: string
  fecha_fin: string
  precio_inicial: number
  precio_final: number
  variacion_pct: number
  faltantes: number
}

export interface DataLoadResponse {
  tickers: string[]
  fuente: string
  reporte: ReporteFila[]
  series_normalizadas: Record<string, Serie>
  mu: Record<string, number>
  correlacion: { tickers: string[]; valores: number[][] }
}

export interface Portafolio {
  pesos: Record<string, number>
  retorno: number
  volatilidad: number
  sharpe: number
}

export interface Metricas {
  retorno_anual: number
  volatilidad: number
  sharpe: number
  sortino: number
  var_95: number
  cvar_95: number
  riqueza_final?: number
  max_drawdown?: number
}

export interface MarkowitzResponse {
  tickers: string[]
  frontera: { retornos: number[]; volatilidades: number[]; sharpe: number[] }
  individuales: { retornos: number[]; volatilidades: number[]; tickers: string[] }
  max_sharpe: Portafolio
  min_varianza: Portafolio
  riqueza: { buy_hold: Serie; rebalanceo: Serie; frecuencia: string }
  metricas: Metricas
  run_id?: string
}
