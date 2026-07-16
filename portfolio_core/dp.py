"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.dp — Rebalanceo multiperiodo por Programación Dinámica (Bellman)
═══════════════════════════════════════════════════════════════════════════════

Formulación (inducción hacia atrás de la ecuación de Bellman):

  Estado   : fracción de asignación 'a' al portafolio riesgoso (tangente / máx.
             Sharpe) frente al portafolio seguro (mínima varianza), DISCRETIZADA
             en una grilla a ∈ {0, paso, 2·paso, …, 1}. Los pesos del portafolio
             son  w(a) = (1−a)·w_seguro + a·w_riesgoso.
  Decisión : elegir la asignación a' para el siguiente periodo.
  Recompensa: log-crecimiento del periodo  log(1 + r_t(a'))  menos el costo de
             transacción  λ · |a'−a| · L   (L = turnover entre anclas).
  Valor    : V_t(a) = max_{a'} [ log(1+r_t(a')) − λ·|a'−a|·L + V_{t+1}(a') ],  V_T ≡ 0.

Compara 3 estrategias sobre la trayectoria real de precios: Buy&Hold, DP Optimizado
y Siempre Rebalancear. Produce la tabla DP (heatmap), la política y el timeline de
rebalanceos.

Ref.: Vaezi Jezeie et al. (2022), "Constrained portfolio optimization with discrete
variables: an algorithmic method based on dynamic programming", PLoS ONE 17(8).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import markowitz
from .config import CAPITAL_INICIAL, DIAS_TRADING_ANIO, TASA_LIBRE_RIESGO
from .metrics import max_drawdown


def _segmentos(n_filas: int, horizonte: int) -> list[np.ndarray]:
    """Divide los índices de días en 'horizonte' periodos contiguos."""
    return [s for s in np.array_split(np.arange(n_filas), horizonte) if len(s)]


def _simular_secuencia(P: np.ndarray, segs: list[np.ndarray], pesos_seq: list[np.ndarray],
                       capital: float, lam: float, rebalancear: bool):
    """
    Simula la riqueza diaria siguiendo una secuencia de pesos objetivo por periodo.
    Rastrea unidades reales (los pesos derivan con los precios) y aplica costo de
    transacción proporcional al turnover real al rebalancear. Devuelve
    (serie_diaria, eventos_rebalanceo, costo_acumulado).
    """
    p_ini = P[segs[0][0]]
    unidades = capital * pesos_seq[0] / p_ini
    serie: list[float] = []
    eventos: list[dict] = []
    costo_acum = 0.0

    for t, seg in enumerate(segs):
        if t > 0 and rebalancear:
            valor = float(unidades @ P[seg[0]])
            w_actual = unidades * P[seg[0]] / valor
            w_obj = pesos_seq[t]
            turnover = float(np.abs(w_obj - w_actual).sum())
            if turnover > 1e-9:
                costo = valor * lam * turnover
                costo_acum += costo
                valor -= costo
                unidades = valor * w_obj / P[seg[0]]
                eventos.append({"periodo": t, "turnover": round(turnover, 4), "costo": round(costo, 2)})
        for dia in seg:
            serie.append(float(unidades @ P[dia]))

    return serie, eventos, round(costo_acum, 2)


def _metricas_serie(serie: list[float], capital: float) -> dict:
    s = np.array(serie)
    ret = np.diff(s) / s[:-1]
    sharpe = float(ret.mean() / ret.std() * np.sqrt(DIAS_TRADING_ANIO)) if ret.std() > 0 else 0.0
    return {
        "riqueza_final": round(float(s[-1]), 2),
        "retorno_total": round(float(s[-1] / capital - 1), 4),
        "sharpe": round(sharpe, 4),
        "max_drawdown": round(max_drawdown(s), 4),
    }


def optimizar_dp(precios: pd.DataFrame, mu, sigma, tickers,
                 horizonte: int = 12, costo_transaccion: float = 0.001,
                 paso_grilla: float = 0.10, capital: float = CAPITAL_INICIAL,
                 rf: float = TASA_LIBRE_RIESGO) -> dict:
    mu = np.asarray(mu, dtype=float)
    sigma = np.asarray(sigma, dtype=float)
    P = precios.to_numpy()
    fechas = [d.strftime("%Y-%m-%d") for d in precios.index]

    # Portafolios ancla (Markowitz)
    w_seguro = markowitz.minima_varianza(mu, sigma)
    w_riesgoso = markowitz.maximo_sharpe(mu, sigma, rf)
    L = float(np.abs(w_riesgoso - w_seguro).sum())

    def pesos(a: float) -> np.ndarray:
        return (1 - a) * w_seguro + a * w_riesgoso

    # Grilla de estados
    n_grid = max(2, round(1 / paso_grilla) + 1)
    grid = np.linspace(0.0, 1.0, n_grid)

    segs = _segmentos(len(precios), horizonte)
    T = len(segs)

    # Retorno realizado de cada periodo t para cada asignación a_j (buy&hold intra-periodo)
    seg_ret = np.zeros((T, n_grid))
    for t, seg in enumerate(segs):
        ratio = P[seg[-1]] / P[seg[0]]
        for j, a in enumerate(grid):
            seg_ret[t, j] = float(pesos(a) @ ratio) - 1.0

    # ─── Inducción hacia atrás de Bellman ───
    V = np.zeros((T + 1, n_grid))
    politica = np.zeros((T, n_grid), dtype=int)
    dif = np.abs(grid[None, :] - grid[:, None])            # |a_j − a_i|  (i filas, j col)
    costo_mat = costo_transaccion * dif * L
    for t in range(T - 1, -1, -1):
        recompensa = np.log1p(seg_ret[t])                  # log(1+r_t(a_j))
        total = recompensa[None, :] - costo_mat + V[t + 1][None, :]  # [i, j]
        V[t] = total.max(axis=1)
        politica[t] = total.argmax(axis=1)

    # ─── Simulación de las 3 estrategias ───
    # DP: parte del portafolio riesgoso (a=1) y sigue la política óptima
    a_idx = n_grid - 1
    seq_dp, seq_a = [], []
    for t in range(T):
        j = int(politica[t, a_idx])
        seq_a.append(round(float(grid[j]), 3))
        seq_dp.append(pesos(grid[j]))
        a_idx = j

    serie_dp, eventos_dp, costo_dp = _simular_secuencia(P, segs, seq_dp, capital, costo_transaccion, True)
    serie_bh, _, _ = _simular_secuencia(P, segs, [w_riesgoso] * T, capital, costo_transaccion, False)
    serie_sr, eventos_sr, costo_sr = _simular_secuencia(P, segs, [w_riesgoso] * T, capital, costo_transaccion, True)

    def _serie(vals):
        return {"fechas": fechas, "valores": [round(v, 2) for v in vals]}

    return {
        "tickers": list(tickers),
        "grid": [round(float(a), 3) for a in grid],
        "tabla_dp": [[round(float(V[t, i]), 4) for i in range(n_grid)] for t in range(T)],
        "politica": [[round(float(grid[int(politica[t, i])]), 3) for i in range(n_grid)] for t in range(T)],
        "trayectoria_dp": seq_a,          # asignación elegida por periodo
        "eventos_rebalanceo": eventos_dp,  # timeline (periodos donde el DP rebalanceó)
        "estrategias": {
            "buy_hold": _serie(serie_bh),
            "dp": _serie(serie_dp),
            "siempre": _serie(serie_sr),
        },
        "metricas": {
            "buy_hold": _metricas_serie(serie_bh, capital),
            "dp": {**_metricas_serie(serie_dp, capital), "costo_acumulado": costo_dp},
            "siempre": {**_metricas_serie(serie_sr, capital), "costo_acumulado": costo_sr},
        },
        "parametros": {
            "horizonte": T, "costo_transaccion": costo_transaccion,
            "paso_grilla": paso_grilla, "n_estados": n_grid, "turnover_anclas": round(L, 4),
        },
    }
