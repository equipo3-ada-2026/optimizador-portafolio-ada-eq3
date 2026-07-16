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

// ─── Módulo 2 · NSGA-II ───
export interface PortafolioGA {
  pesos: Record<string, number>
  retorno: number
  volatilidad: number
  sharpe: number
}

export interface Snapshot {
  generacion: number
  puntos: { retorno: number; volatilidad: number }[]
  hypervolume: number
  igd: number
}

export interface NSGA2Response {
  tickers: string[]
  frente: PortafolioGA[]
  representativos: { conservador: PortafolioGA; agresivo: PortafolioGA; max_sharpe: PortafolioGA }
  convergencia: { generaciones: number[]; hypervolume: number[]; igd: number[] }
  snapshots: Snapshot[]
  markowitz_frontera: { retornos: number[]; volatilidades: number[]; sharpe: number[] }
  riqueza: { buy_hold: Serie; rebalanceo: Serie; frecuencia: string }
  metricas: Metricas
  parametros: Record<string, number>
  run_id?: string
}

// ─── Módulo 3 · Programación Dinámica ───
export interface DPMetricas {
  riqueza_final: number
  retorno_total: number
  sharpe: number
  max_drawdown: number
  costo_acumulado?: number
}

export interface DPResponse {
  tickers: string[]
  grid: number[]
  tabla_dp: number[][]        // [periodo][estado]
  politica: number[][]
  trayectoria_dp: number[]    // asignación elegida por periodo
  eventos_rebalanceo: { periodo: number; turnover: number; costo: number }[]
  estrategias: { buy_hold: Serie; dp: Serie; siempre: Serie }
  metricas: { buy_hold: DPMetricas; dp: DPMetricas; siempre: DPMetricas }
  parametros: Record<string, number>
  run_id?: string
}

// ─── Módulo 4 · Comparación cruzada ───
export interface MetodoMetricas {
  riqueza_final: number
  retorno_total: number
  retorno_anual: number
  volatilidad: number
  sharpe: number
  sortino: number
  var_95: number
  cvar_95: number
  max_drawdown: number
}

export interface MetodoComparado {
  nombre: string
  tipo: string
  serie: number[]
  metricas: MetodoMetricas
  pesos: Record<string, number> | null
}

export interface CompareResponse {
  tickers: string[]
  fechas: string[]
  metodos: MetodoComparado[]
  ranking: { por_sharpe: string[]; por_riqueza: string[]; ganador: string }
  parametros: Record<string, number | string>
  run_id?: string
}

// ─── Análisis de complejidad ───
export interface AjusteComplejidad {
  modelo: string
  exponente: number | null
  r2: number
  curva: number[]
}
export interface AnalisisComplejidad {
  algoritmo: string
  variable: string
  sizes: number[]
  times: number[]
  ajuste: AjusteComplejidad
  teorica?: { notacion: string; justificacion: string }
}
export interface ComplexityResponse {
  analisis: AnalisisComplejidad[]
}

// ─── Modelo de datos (diccionario) ───
export interface CampoDic { nombre: string; tipo: string; descripcion: string; ejemplo: string }
export interface EntidadDic { nombre: string; tipo: string; descripcion: string; campos: CampoDic[] }
export interface EmpresaCat { ticker: string; nombre_completo: string; nombre_corto: string; sector: string; bolsa: string; descripcion: string }
export interface DiccionarioResponse {
  titulo: string
  descripcion: string
  entidades: EntidadDic[]
  catalogo_empresas: EmpresaCat[]
}

// ─── Backtesting ───
export interface BacktestResponse {
  tickers: string[]
  fecha_corte: string
  fraccion_train: number
  pesos: Record<string, number>
  in_sample: MetodoMetricas
  out_sample: MetodoMetricas
  serie_train: Serie
  serie_test: Serie
}
