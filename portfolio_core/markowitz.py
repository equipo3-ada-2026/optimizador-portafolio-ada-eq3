"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.markowitz — Optimización media-varianza (Markowitz, 1952)
═══════════════════════════════════════════════════════════════════════════════

Resuelve, con scipy.optimize (SLSQP), los portafolios de:
  • mínima varianza global
  • máximo ratio de Sharpe
y construye la frontera eficiente (barrido de retornos objetivo).

Restricciones: long-only (0 ≤ wᵢ ≤ 1) y presupuesto (Σwᵢ = 1).

Referencia: Markowitz, H. (1952) "Portfolio Selection", Journal of Finance 7(1).
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import minimize

from .config import FRONTERA_N_PUNTOS, TASA_LIBRE_RIESGO
from .metrics import sharpe_ratio, volatilidad, retorno_esperado


def _restricciones_base(n: int):
    """Restricción de presupuesto Σw = 1 y límites long-only."""
    cons = ({"type": "eq", "fun": lambda w: np.sum(w) - 1.0},)
    bounds = tuple((0.0, 1.0) for _ in range(n))
    w0 = np.repeat(1.0 / n, n)  # arranque en portafolio equiponderado
    return cons, bounds, w0


def minima_varianza(mu: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """Portafolio de mínima varianza global."""
    n = len(mu)
    cons, bounds, w0 = _restricciones_base(n)
    res = minimize(lambda w: w @ sigma @ w, w0, method="SLSQP",
                   bounds=bounds, constraints=cons)
    return res.x


def maximo_sharpe(mu: np.ndarray, sigma: np.ndarray,
                  rf: float = TASA_LIBRE_RIESGO) -> np.ndarray:
    """Portafolio tangente (máximo ratio de Sharpe)."""
    n = len(mu)
    cons, bounds, w0 = _restricciones_base(n)
    # minimizamos el Sharpe negativo
    res = minimize(lambda w: -sharpe_ratio(w, mu, sigma, rf), w0, method="SLSQP",
                   bounds=bounds, constraints=cons)
    return res.x


def _min_var_para_retorno(mu: np.ndarray, sigma: np.ndarray,
                          retorno_objetivo: float) -> np.ndarray:
    """Mínima varianza sujeta a un retorno objetivo (un punto de la frontera)."""
    n = len(mu)
    cons = (
        {"type": "eq", "fun": lambda w: np.sum(w) - 1.0},
        {"type": "eq", "fun": lambda w: retorno_esperado(w, mu) - retorno_objetivo},
    )
    bounds = tuple((0.0, 1.0) for _ in range(n))
    w0 = np.repeat(1.0 / n, n)
    res = minimize(lambda w: w @ sigma @ w, w0, method="SLSQP",
                   bounds=bounds, constraints=cons)
    return res.x if res.success else w0


def frontera_eficiente(mu: np.ndarray, sigma: np.ndarray,
                       n_puntos: int = FRONTERA_N_PUNTOS) -> dict:
    """
    Construye la frontera eficiente barriendo retornos objetivo entre el retorno
    del portafolio de mínima varianza y el retorno máximo individual.

    Devuelve dict con listas paralelas: 'retornos', 'volatilidades', y opcional 'sharpe'.
    """
    mu = np.asarray(mu, dtype=float)
    sigma = np.asarray(sigma, dtype=float)

    w_minvar = minima_varianza(mu, sigma)
    ret_min = retorno_esperado(w_minvar, mu)
    ret_max = float(mu.max())
    objetivos = np.linspace(ret_min, ret_max, n_puntos)

    rets, vols, shs = [], [], []
    for obj in objetivos:
        w = _min_var_para_retorno(mu, sigma, obj)
        rets.append(round(retorno_esperado(w, mu), 6))
        vols.append(round(volatilidad(w, sigma), 6))
        shs.append(round(sharpe_ratio(w, mu, sigma), 6))
    return {"retornos": rets, "volatilidades": vols, "sharpe": shs}


def puntos_individuales(mu: np.ndarray, sigma: np.ndarray) -> dict:
    """Retorno y volatilidad de cada activo individual (para el scatter)."""
    mu = np.asarray(mu, dtype=float)
    sigma = np.asarray(sigma, dtype=float)
    rets = [round(float(m), 6) for m in mu]
    vols = [round(float(np.sqrt(sigma[i, i])), 6) for i in range(len(mu))]
    return {"retornos": rets, "volatilidades": vols}


def optimizar(mu: np.ndarray, sigma: np.ndarray, tickers: list[str],
              rf: float = TASA_LIBRE_RIESGO, n_puntos: int = FRONTERA_N_PUNTOS) -> dict:
    """
    Resultado completo del Módulo 1 (Markowitz), serializable:
      - frontera eficiente
      - puntos individuales
      - portafolios máx Sharpe y mín varianza (pesos + métricas)
    """
    mu = np.asarray(mu, dtype=float)
    sigma = np.asarray(sigma, dtype=float)

    w_sharpe = maximo_sharpe(mu, sigma, rf)
    w_minvar = minima_varianza(mu, sigma)

    def _pack(w):
        return {
            "pesos": {t: round(float(wi), 6) for t, wi in zip(tickers, w)},
            "retorno": round(retorno_esperado(w, mu), 6),
            "volatilidad": round(volatilidad(w, sigma), 6),
            "sharpe": round(sharpe_ratio(w, mu, sigma, rf), 6),
        }

    return {
        "frontera": frontera_eficiente(mu, sigma, n_puntos),
        "individuales": {**puntos_individuales(mu, sigma), "tickers": list(tickers)},
        "max_sharpe": _pack(w_sharpe),
        "min_varianza": _pack(w_minvar),
    }
