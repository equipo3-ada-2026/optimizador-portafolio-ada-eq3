"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.backtest — Backtesting out-of-sample
═══════════════════════════════════════════════════════════════════════════════

Evalúa la capacidad de GENERALIZACIÓN del portafolio óptimo: se optimiza sobre un
periodo de entrenamiento (in-sample) y se evalúa sobre un periodo posterior no
visto (out-of-sample). Reporta métricas de riesgo avanzadas (VaR, CVaR, drawdown)
en ambos tramos, evidenciando el típico deterioro fuera de muestra.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import markowitz as mk
from .config import CAPITAL_INICIAL, TASA_LIBRE_RIESGO
from .data import estadisticas_anualizadas, retornos_log
from .metrics import metricas_desde_riqueza, simular_rebalanceo


def backtest_out_of_sample(precios: pd.DataFrame, tickers, fraccion_train: float = 0.7,
                           rebalanceo: str = "Mensual", capital: float = CAPITAL_INICIAL,
                           costo_transaccion: float = 0.001, rf: float = TASA_LIBRE_RIESGO) -> dict:
    n = len(precios)
    corte = int(n * fraccion_train)
    train, test = precios.iloc[:corte], precios.iloc[corte:]

    # Optimización (máx. Sharpe) SOLO con datos de entrenamiento
    mu_tr, sig_tr = estadisticas_anualizadas(retornos_log(train))
    w = mk.maximo_sharpe(mu_tr.to_numpy(), sig_tr.to_numpy(), rf)

    serie_train = simular_rebalanceo(w, train, rebalanceo, capital, costo_transaccion)
    serie_test = simular_rebalanceo(w, test, rebalanceo, capital, costo_transaccion)

    def _serie(s):
        return {"fechas": [d.strftime("%Y-%m-%d") for d in s.index], "valores": [round(float(v), 2) for v in s.to_numpy()]}

    return {
        "tickers": list(tickers),
        "fecha_corte": str(precios.index[corte].date()),
        "fraccion_train": fraccion_train,
        "pesos": {t: round(float(x), 6) for t, x in zip(tickers, w)},
        "in_sample": metricas_desde_riqueza(serie_train.to_numpy(), capital),
        "out_sample": metricas_desde_riqueza(serie_test.to_numpy(), capital),
        "serie_train": _serie(serie_train),
        "serie_test": _serie(serie_test),
    }
