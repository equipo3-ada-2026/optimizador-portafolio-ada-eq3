// Estado global de los parámetros del sidebar (compartido entre todos los módulos).
import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { getConfig } from '../api/client'
import type { AppConfig, SidebarParams } from '../api/types'

interface Ctx {
  params: SidebarParams
  setParams: (p: Partial<SidebarParams>) => void
  config: AppConfig | null
}

const ParamsContext = createContext<Ctx | null>(null)

const DEFECTOS: SidebarParams = {
  tickers: ['FSM', 'VOLCABC1.LM', 'ABX.TO', 'BVN', 'BHP'],
  inicio: '2015-01-01',
  fin: '2024-12-31',
  capital: 100000,
  use_live: false,
  rebalanceo: 'Mensual',
  poblacion: 100,
  generaciones: 80,
  prob_cruce: 0.9,
  prob_mutacion: 0.2,
  costo_transaccion: 0.001,
  horizonte: 12,
  paso_grilla: 0.1,
}

export function ParamsProvider({ children }: { children: ReactNode }) {
  const [params, setParamsState] = useState<SidebarParams>(DEFECTOS)
  const [config, setConfig] = useState<AppConfig | null>(null)

  useEffect(() => {
    getConfig()
      .then((cfg) => {
        setConfig(cfg)
        setParamsState((prev) => ({
          ...prev,
          tickers: cfg.tickers_default,
          inicio: cfg.fecha_inicio,
          fin: cfg.fecha_fin,
          capital: cfg.capital_inicial,
          rebalanceo: cfg.frecuencia_default,
        }))
      })
      .catch(() => { /* backend aún no disponible: se usan los defectos */ })
  }, [])

  const setParams = (p: Partial<SidebarParams>) =>
    setParamsState((prev) => ({ ...prev, ...p }))

  return (
    <ParamsContext.Provider value={{ params, setParams, config }}>
      {children}
    </ParamsContext.Provider>
  )
}

export function useParams(): Ctx {
  const ctx = useContext(ParamsContext)
  if (!ctx) throw new Error('useParams debe usarse dentro de ParamsProvider')
  return ctx
}
