"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.compare — Módulo 4: comparación cruzada de métodos
═══════════════════════════════════════════════════════════════════════════════

Integra los resultados de todos los métodos sobre la MISMA trayectoria de precios
y capital: Buy & Hold (equiponderado), Markowitz, NSGA-II (GA), DP Optimizado y
—opcionalmente— algoritmos extra (Risk Parity). Produce las series de riqueza
superpuestas, la tabla de métricas y el ranking automático.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import dp as dp_mod
from . import markowitz as mk
from . import nsga2 as ga
from .config import CAPITAL_INICIAL, TASA_LIBRE_RIESGO
from .metrics import metricas_desde_riqueza, simular_buy_and_hold, simular_rebalanceo


def comparar_metodos(precios: pd.DataFrame, mu, sigma, tickers,
                     rebalanceo: str = "Mensual", capital: float = CAPITAL_INICIAL,
                     poblacion: int = 80, generaciones: int = 60,
                     costo_transaccion: float = 0.001, horizonte: int = 12,
                     paso_grilla: float = 0.10, incluir_extra: bool = True,
                     rf: float = TASA_LIBRE_RIESGO) -> dict:
    mu = np.asarray(mu, dtype=float)
    sigma = np.asarray(sigma, dtype=float)
    n = len(tickers)
    fechas = [d.strftime("%Y-%m-%d") for d in precios.index]

    metodos: list[dict] = []

    def _agregar(nombre: str, tipo: str, serie: pd.Series, pesos=None):
        metodos.append({
            "nombre": nombre, "tipo": tipo,
            "serie": [round(float(v), 2) for v in np.asarray(serie)],
            "metricas": metricas_desde_riqueza(np.asarray(serie), capital),
            "pesos": ({t: round(float(w), 4) for t, w in zip(tickers, pesos)} if pesos is not None else None),
        })

    # 1) Buy & Hold equiponderado (baseline ingenuo)
    w_eq = np.repeat(1.0 / n, n)
    _agregar("Buy & Hold (equiponderado)", "baseline", simular_buy_and_hold(w_eq, precios, capital), w_eq)

    # 2) Markowitz (máximo Sharpe, rebalanceado)
    w_mk = mk.maximo_sharpe(mu, sigma, rf)
    _agregar("Markowitz (máx. Sharpe)", "markowitz",
             simular_rebalanceo(w_mk, precios, rebalanceo, capital, costo_transaccion), w_mk)

    # 3) NSGA-II (mejor Sharpe del frente, rebalanceado)
    res_ga = ga.optimizar_nsga2(mu, sigma, tickers, poblacion=poblacion, generaciones=generaciones)
    w_ga = np.array(list(res_ga["representativos"]["max_sharpe"]["pesos"].values()))
    _agregar("NSGA-II (GA)", "genetico",
             simular_rebalanceo(w_ga, precios, rebalanceo, capital, costo_transaccion), w_ga)

    # 4) DP Optimizado
    res_dp = dp_mod.optimizar_dp(precios, mu, sigma, tickers, horizonte=horizonte,
                                 costo_transaccion=costo_transaccion, paso_grilla=paso_grilla, capital=capital)
    _agregar("DP Optimizado", "dp", np.array(res_dp["estrategias"]["dp"]["valores"]))

    # 5) (Extra) Risk Parity — se añade si el módulo extra está disponible
    if incluir_extra:
        try:
            from . import extra
            w_rp = extra.risk_parity(sigma)
            _agregar("Risk Parity", "extra",
                     simular_rebalanceo(w_rp, precios, rebalanceo, capital, costo_transaccion), w_rp)
        except Exception:
            pass

    # ─── Ranking automático ───
    por_sharpe = sorted(metodos, key=lambda m: m["metricas"]["sharpe"], reverse=True)
    por_riqueza = sorted(metodos, key=lambda m: m["metricas"]["riqueza_final"], reverse=True)
    ranking = {
        "por_sharpe": [m["nombre"] for m in por_sharpe],
        "por_riqueza": [m["nombre"] for m in por_riqueza],
        "ganador": por_sharpe[0]["nombre"],
    }

    return {
        "tickers": list(tickers),
        "fechas": fechas,
        "metodos": metodos,
        "ranking": ranking,
        "parametros": {
            "rebalanceo": rebalanceo, "capital": capital, "costo_transaccion": costo_transaccion,
            "poblacion": poblacion, "generaciones": generaciones, "horizonte": horizonte,
        },
    }
