"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.extra — Algoritmos complementarios (valor agregado)
═══════════════════════════════════════════════════════════════════════════════

Amplían la comparación y demuestran más técnicas del curso ADA:
  • Risk Parity           — asignación por paridad de riesgo (punto fijo).
  • Branch & Bound        — selección con restricción de cardinalidad (Tema 11).
  • Simulated Annealing   — metaheurística de recocido simulado.

Las funciones de B&B y SA registran su traza de ejecución (nodos/iteraciones)
para alimentar la visualización paso a paso.
"""
from __future__ import annotations

import math
import random

import numpy as np

from . import markowitz as mk
from .config import TASA_LIBRE_RIESGO
from .metrics import retorno_esperado, sharpe_ratio, volatilidad


# ─────────────────────────────────────────────────────────────────────────────
#  Risk Parity — cada activo aporta el mismo riesgo al portafolio
# ─────────────────────────────────────────────────────────────────────────────
def risk_parity(sigma, iteraciones: int = 800) -> np.ndarray:
    """Pesos de paridad de riesgo por iteración de punto fijo (long-only, Σw=1)."""
    sigma = np.asarray(sigma, dtype=float)
    n = len(sigma)
    w = np.repeat(1.0 / n, n)
    for _ in range(iteraciones):
        var = float(w @ sigma @ w)
        rc = w * (sigma @ w)                 # contribución de riesgo por activo
        objetivo = var / n                   # contribución objetivo (igual para todos)
        w = w * objetivo / (rc + 1e-12)
        w = np.clip(w, 0, None)
        w /= w.sum()
    return w


# ─────────────────────────────────────────────────────────────────────────────
#  Branch & Bound — selección con cardinalidad (máx. Sharpe con ≤ K activos)
# ─────────────────────────────────────────────────────────────────────────────
def _sharpe_subconjunto(indices, mu, sigma, rf) -> tuple[float, np.ndarray]:
    """Máximo Sharpe usando solo los activos de 'indices' (resto peso 0)."""
    if not indices:
        return -1e9, np.zeros(len(mu))
    sub_mu = mu[list(indices)]
    sub_sigma = sigma[np.ix_(list(indices), list(indices))]
    w_sub = mk.maximo_sharpe(sub_mu, sub_sigma, rf)
    w = np.zeros(len(mu))
    for k, i in enumerate(indices):
        w[i] = w_sub[k]
    return sharpe_ratio(w, mu, sigma, rf), w


def branch_and_bound_cardinalidad(mu, sigma, tickers, K: int = 3,
                                  rf: float = TASA_LIBRE_RIESGO) -> dict:
    """
    Selecciona a lo más K activos maximizando el Sharpe, explorando el árbol de
    decisiones (incluir/excluir) con poda por cota superior. Registra la traza.
    """
    mu = np.asarray(mu, dtype=float)
    sigma = np.asarray(sigma, dtype=float)
    n = len(mu)
    mejor = {"sharpe": -1e9, "pesos": np.zeros(n), "seleccion": []}
    traza: list[dict] = []
    stats = {"explorados": 0, "podados": 0}

    # Cota superior: Sharpe usando TODOS los candidatos disponibles (relajación sin cardinalidad)
    def cota(incluidos, disponibles):
        s, _ = _sharpe_subconjunto(incluidos + disponibles, mu, sigma, rf)
        return s

    def ramificar(i, incluidos, disponibles):
        stats["explorados"] += 1
        # Poda por cota superior
        c = cota(incluidos, [d for d in disponibles if d >= i])
        if c <= mejor["sharpe"] + 1e-9:
            stats["podados"] += 1
            traza.append({"evento": "podar", "nivel": i, "incluidos": list(incluidos),
                          "cota": round(c, 4), "mejor": round(mejor["sharpe"], 4)})
            return
        if i == n or len(incluidos) == K:
            s, w = _sharpe_subconjunto(incluidos, mu, sigma, rf)
            traza.append({"evento": "hoja", "incluidos": [tickers[j] for j in incluidos], "sharpe": round(s, 4)})
            if s > mejor["sharpe"]:
                mejor.update(sharpe=s, pesos=w, seleccion=list(incluidos))
                traza.append({"evento": "mejora", "incluidos": [tickers[j] for j in incluidos], "sharpe": round(s, 4)})
            return
        # Rama 1: incluir el activo i (si no excede K)
        if len(incluidos) < K:
            traza.append({"evento": "incluir", "activo": tickers[i], "nivel": i})
            ramificar(i + 1, incluidos + [i], disponibles)
        # Rama 2: excluir el activo i
        traza.append({"evento": "excluir", "activo": tickers[i], "nivel": i})
        ramificar(i + 1, incluidos, disponibles)

    ramificar(0, [], list(range(n)))

    return {
        "tickers": list(tickers), "K": K,
        "seleccion": [tickers[j] for j in mejor["seleccion"]],
        "pesos": {t: round(float(w), 6) for t, w in zip(tickers, mejor["pesos"])},
        "sharpe": round(float(mejor["sharpe"]), 6),
        "retorno": round(float(retorno_esperado(mejor["pesos"], mu)), 6),
        "volatilidad": round(float(volatilidad(mejor["pesos"], sigma)), 6),
        "nodos_explorados": stats["explorados"], "nodos_podados": stats["podados"],
        "traza": traza,
    }


# ─────────────────────────────────────────────────────────────────────────────
#  Simulated Annealing — maximizar Sharpe por recocido simulado
# ─────────────────────────────────────────────────────────────────────────────
def simulated_annealing(mu, sigma, tickers, t0: float = 1.0, t_min: float = 1e-3,
                        alpha: float = 0.95, iters_por_temp: int = 30,
                        semilla: int = 7, rf: float = TASA_LIBRE_RIESGO) -> dict:
    """Optimiza los pesos (máx. Sharpe) con recocido simulado. Registra la traza."""
    rng = random.Random(semilla)
    mu = np.asarray(mu, dtype=float)
    sigma = np.asarray(sigma, dtype=float)
    n = len(mu)

    def normal(w):
        w = np.clip(w, 0, None)
        return w / w.sum() if w.sum() > 0 else np.repeat(1.0 / n, n)

    def costo(w):
        return -sharpe_ratio(w, mu, sigma, rf)  # minimizamos el Sharpe negativo

    s = normal(np.array([rng.random() for _ in range(n)]))
    c = costo(s)
    mejor_s, mejor_c = s.copy(), c
    T = t0
    traza: list[dict] = []
    it = 0
    while T > t_min:
        for _ in range(iters_por_temp):
            it += 1
            vecino = normal(s + np.array([rng.uniform(-0.15, 0.15) for _ in range(n)]))
            cv = costo(vecino)
            delta = cv - c
            acepta = delta < 0 or rng.random() < math.exp(-delta / T)
            if acepta:
                s, c = vecino, cv
                if c < mejor_c:
                    mejor_s, mejor_c = s.copy(), c
        traza.append({"iter": it, "temp": round(T, 5), "sharpe_actual": round(-c, 4),
                      "mejor_sharpe": round(-mejor_c, 4)})
        T *= alpha

    return {
        "tickers": list(tickers),
        "pesos": {t: round(float(w), 6) for t, w in zip(tickers, mejor_s)},
        "sharpe": round(float(-mejor_c), 6),
        "retorno": round(float(retorno_esperado(mejor_s, mu)), 6),
        "volatilidad": round(float(volatilidad(mejor_s, sigma)), 6),
        "iteraciones": it, "traza": traza,
    }
