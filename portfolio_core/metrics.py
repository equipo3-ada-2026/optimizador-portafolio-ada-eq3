"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.metrics — Métricas de riesgo/retorno y simulación de riqueza
═══════════════════════════════════════════════════════════════════════════════

Todas las funciones operan sobre arrays/DataFrames de numpy/pandas y devuelven
tipos nativos de Python (float/list) para ser directamente serializables por el
backend. Convención: 'pesos' es un vector que suma 1; 'retornos' son log-returns
diarios (DataFrame Fecha x activos).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import CAPITAL_INICIAL, DIAS_TRADING_ANIO, TASA_LIBRE_RIESGO
from .config import FRECUENCIAS_REBALANCEO


# ─── Retorno / riesgo anualizados de un portafolio ───────────────────────────
def retorno_esperado(pesos: np.ndarray, mu: np.ndarray) -> float:
    """Retorno anual esperado del portafolio: wᵀ·μ."""
    return float(np.dot(pesos, mu))


def volatilidad(pesos: np.ndarray, sigma: np.ndarray) -> float:
    """Volatilidad (desviación estándar) anual del portafolio: √(wᵀ·Σ·w)."""
    return float(np.sqrt(pesos @ sigma @ pesos))


def sharpe_ratio(pesos: np.ndarray, mu: np.ndarray, sigma: np.ndarray,
                 rf: float = TASA_LIBRE_RIESGO) -> float:
    """Ratio de Sharpe: (retorno − rf) / volatilidad."""
    vol = volatilidad(pesos, sigma)
    if vol == 0:
        return 0.0
    return (retorno_esperado(pesos, mu) - rf) / vol


# ─── Métricas basadas en la serie de retornos del portafolio ─────────────────
def retornos_portafolio(pesos: np.ndarray, retornos: pd.DataFrame) -> pd.Series:
    """Serie temporal de retornos diarios del portafolio dado un vector de pesos."""
    return retornos @ np.asarray(pesos)


def sortino_ratio(pesos: np.ndarray, retornos: pd.DataFrame,
                  rf: float = TASA_LIBRE_RIESGO) -> float:
    """
    Ratio de Sortino: penaliza solo la volatilidad a la baja (downside deviation).
    """
    r = retornos @ np.asarray(pesos)
    rf_diario = rf / DIAS_TRADING_ANIO
    exceso = r - rf_diario
    downside = exceso[exceso < 0]
    dd = np.sqrt(np.mean(np.square(downside))) if len(downside) else 0.0
    if dd == 0:
        return 0.0
    ret_anual = float(np.mean(exceso) * DIAS_TRADING_ANIO)
    return ret_anual / (dd * np.sqrt(DIAS_TRADING_ANIO))


def max_drawdown(riqueza: np.ndarray | pd.Series) -> float:
    """Máxima caída pico-a-valle (valor negativo o cero), como fracción."""
    r = np.asarray(riqueza, dtype=float)
    picos = np.maximum.accumulate(r)
    caidas = (r - picos) / picos
    return float(caidas.min()) if len(caidas) else 0.0


def valor_en_riesgo(retornos_diarios: np.ndarray | pd.Series,
                    nivel: float = 0.95) -> float:
    """VaR histórico (positivo = pérdida potencial) al nivel de confianza dado."""
    r = np.asarray(retornos_diarios, dtype=float)
    if len(r) == 0:
        return 0.0
    q = np.quantile(r, 1 - nivel)
    return float(-q)


def cvar(retornos_diarios: np.ndarray | pd.Series, nivel: float = 0.95) -> float:
    """CVaR / Expected Shortfall: pérdida media en la cola peor (1−nivel)."""
    r = np.asarray(retornos_diarios, dtype=float)
    if len(r) == 0:
        return 0.0
    q = np.quantile(r, 1 - nivel)
    cola = r[r <= q]
    return float(-cola.mean()) if len(cola) else 0.0


# ─── Simulación de evolución de riqueza ──────────────────────────────────────
def simular_buy_and_hold(pesos: np.ndarray, precios: pd.DataFrame,
                         capital: float = CAPITAL_INICIAL) -> pd.Series:
    """
    Buy & Hold: compra inicial según 'pesos' y se mantiene. La riqueza evoluciona
    con los precios (las ponderaciones derivan naturalmente).
    """
    pesos = np.asarray(pesos, dtype=float)
    precios_ini = precios.iloc[0].to_numpy()
    # nº de "unidades" compradas de cada activo con el capital asignado
    unidades = (capital * pesos) / precios_ini
    riqueza = precios.to_numpy() @ unidades
    return pd.Series(riqueza, index=precios.index, name="Buy&Hold")


def simular_rebalanceo(pesos: np.ndarray, precios: pd.DataFrame,
                       frecuencia: str = "Mensual",
                       capital: float = CAPITAL_INICIAL,
                       costo_transaccion: float = 0.0) -> pd.Series:
    """
    Estrategia rebalanceada a pesos objetivo 'pesos' cada 'frecuencia'.
    Aplica opcionalmente un costo de transacción proporcional al turnover.
    """
    pesos = np.asarray(pesos, dtype=float)
    paso = FRECUENCIAS_REBALANCEO.get(frecuencia, 21)
    precios_np = precios.to_numpy()
    n = len(precios)

    valor = capital
    # unidades iniciales
    unidades = (valor * pesos) / precios_np[0]
    serie = [valor]
    pesos_actuales = pesos.copy()

    for t in range(1, n):
        valor = float(precios_np[t] @ unidades)
        # pesos derivados por el movimiento de precios
        holding_val = precios_np[t] * unidades
        pesos_actuales = holding_val / valor if valor > 0 else pesos_actuales
        # rebalanceo periódico
        if t % paso == 0:
            turnover = np.sum(np.abs(pesos - pesos_actuales))
            costo = valor * costo_transaccion * turnover
            valor -= costo
            unidades = (valor * pesos) / precios_np[t]
        serie.append(valor)

    return pd.Series(serie, index=precios.index, name=f"Rebalanceo-{frecuencia}")


# ─── Paquete de métricas para la UI ──────────────────────────────────────────
def resumen_portafolio(pesos: np.ndarray, mu: np.ndarray, sigma: np.ndarray,
                       retornos: pd.DataFrame, riqueza: pd.Series | None = None,
                       rf: float = TASA_LIBRE_RIESGO) -> dict:
    """Dict con todas las métricas clave de un portafolio, listo para serializar."""
    r_port = retornos @ np.asarray(pesos)
    out = {
        "retorno_anual": round(retorno_esperado(pesos, mu), 4),
        "volatilidad": round(volatilidad(pesos, sigma), 4),
        "sharpe": round(sharpe_ratio(pesos, mu, sigma, rf), 4),
        "sortino": round(sortino_ratio(pesos, retornos, rf), 4),
        "var_95": round(valor_en_riesgo(r_port, 0.95), 4),
        "cvar_95": round(cvar(r_port, 0.95), 4),
    }
    if riqueza is not None:
        out["riqueza_final"] = round(float(riqueza.iloc[-1]), 2)
        out["max_drawdown"] = round(max_drawdown(riqueza), 4)
    return out


def metricas_desde_riqueza(riqueza, capital: float = CAPITAL_INICIAL) -> dict:
    """
    Métricas calculadas directamente desde una serie de riqueza (para comparar
    estrategias de forma homogénea, sin depender de los pesos).
    """
    s = np.asarray(riqueza, dtype=float)
    ret = np.diff(s) / s[:-1]
    vol = float(ret.std() * np.sqrt(DIAS_TRADING_ANIO)) if len(ret) else 0.0
    sharpe = float(ret.mean() / ret.std() * np.sqrt(DIAS_TRADING_ANIO)) if ret.std() > 0 else 0.0
    return {
        "riqueza_final": round(float(s[-1]), 2),
        "retorno_total": round(float(s[-1] / capital - 1), 4),
        "retorno_anual": round(float(ret.mean() * DIAS_TRADING_ANIO), 4),
        "volatilidad": round(vol, 4),
        "sharpe": round(sharpe, 4),
        "sortino": round(float(ret.mean() * DIAS_TRADING_ANIO /
                               (np.sqrt(np.mean(np.square(ret[ret < 0]))) * np.sqrt(DIAS_TRADING_ANIO)))
                         if (ret < 0).any() else 0.0, 4),
        "var_95": round(valor_en_riesgo(ret, 0.95), 4),
        "cvar_95": round(cvar(ret, 0.95), 4),
        "max_drawdown": round(max_drawdown(s), 4),
    }
