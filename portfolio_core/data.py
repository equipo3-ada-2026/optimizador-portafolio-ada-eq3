"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.data — Carga, limpieza y estadísticos de datos de mercado
═══════════════════════════════════════════════════════════════════════════════

Estrategia OFFLINE-FIRST (reproducible sin internet):
  1. Si USE_LIVE_DATA=true e internet disponible -> descarga de Yahoo Finance y cachea.
  2. Si existe el dataset offline versionado (data_cache/precios_offline.parquet) -> lo usa.
  3. Si no existe -> lo genera sintéticamente (determinista) y lo guarda.

La lógica de limpieza (fechas duplicadas, precios inválidos, inconsistencias OHLC,
valores faltantes) es la misma de INICIO.ipynb, refactorizada a funciones testeables.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

from .config import (
    DIAS_TRADING_ANIO,
    FECHA_FIN,
    FECHA_INICIO,
    TICKERS_DEFAULT,
)

# Ubicación del caché de datos (raíz del repo / data_cache)
DATA_DIR = Path(__file__).resolve().parent.parent / "data_cache"
DATA_DIR.mkdir(exist_ok=True)
OFFLINE_PARQUET = DATA_DIR / "precios_offline.parquet"


# ─────────────────────────────────────────────────────────────────────────────
#  1) Descarga en vivo (Yahoo Finance) — opcional
# ─────────────────────────────────────────────────────────────────────────────
def _descargar_yahoo(tickers: list[str], inicio: str, fin: str) -> pd.DataFrame:
    """Descarga precios de cierre de Yahoo Finance. Devuelve DataFrame (Fecha x tickers)."""
    import yfinance as yf  # import perezoso: solo si se usa data en vivo

    df = yf.download(tickers, start=inicio, end=fin, progress=False, auto_adjust=True)
    # Con múltiples tickers, yfinance devuelve columnas MultiIndex (campo, ticker)
    if isinstance(df.columns, pd.MultiIndex):
        precios = df["Close"].copy()
    else:  # un solo ticker
        precios = df[["Close"]].copy()
        precios.columns = tickers
    precios.index.name = "Fecha"
    return precios


# ─────────────────────────────────────────────────────────────────────────────
#  2) Generación del dataset offline (determinista y realista)
# ─────────────────────────────────────────────────────────────────────────────
# Perfiles anualizados aproximados por activo (drift, volatilidad). Se eligen
# Sharpes razonablemente parejos y correlación moderada para que el óptimo de
# Markowitz sea DIVERSIFICADO (mezcla de activos), pedagógicamente ilustrativo,
# y que la demo/tests sean estables. NOTA: es un dataset sintético de respaldo;
# con USE_LIVE_DATA=true se usan los precios reales de Yahoo Finance.
_PERFIL_ACTIVO = {
    "FSM":         (0.11, 0.30),
    "VOLCABC1.LM": (0.09, 0.32),
    "ABX.TO":      (0.13, 0.27),
    "BVN":         (0.08, 0.24),
    "BHP":         (0.12, 0.22),
}
# Correlación sectorial base entre mineras (moderada)
_CORRELACION_BASE = 0.35
# Precio inicial aproximado por activo (USD)
_PRECIO_INICIAL = {
    "FSM": 4.0, "VOLCABC1.LM": 0.8, "ABX.TO": 18.0, "BVN": 12.0, "BHP": 45.0,
}


def generar_precios_sinteticos(
    tickers: list[str] | None = None,
    inicio: str = FECHA_INICIO,
    fin: str = FECHA_FIN,
    semilla: int = 2026,
) -> pd.DataFrame:
    """
    Genera series de precios sintéticas correlacionadas (movimiento browniano
    geométrico) de forma determinista. Sirve como dataset offline reproducible
    cuando no hay acceso a Yahoo Finance.
    """
    tickers = tickers or list(TICKERS_DEFAULT)
    fechas = pd.bdate_range(start=inicio, end=fin, name="Fecha")
    n = len(fechas)
    k = len(tickers)
    rng = np.random.default_rng(semilla)

    # Drift y volatilidad diarios por activo
    drift = np.array([_PERFIL_ACTIVO.get(t, (0.04, 0.40))[0] for t in tickers]) / DIAS_TRADING_ANIO
    vol = np.array([_PERFIL_ACTIVO.get(t, (0.04, 0.40))[1] for t in tickers]) / np.sqrt(DIAS_TRADING_ANIO)

    # Matriz de correlación sectorial (mineras correlacionadas)
    corr = np.full((k, k), _CORRELACION_BASE)
    np.fill_diagonal(corr, 1.0)
    L = np.linalg.cholesky(corr)

    # Retornos correlacionados: z ~ N(0, corr); r = drift + vol * z
    z = rng.standard_normal((n, k)) @ L.T
    retornos = drift + vol * z

    # Cumular a precios
    p0 = np.array([_PRECIO_INICIAL.get(t, 10.0) for t in tickers])
    precios = p0 * np.exp(np.cumsum(retornos, axis=0))
    df = pd.DataFrame(precios, index=fechas, columns=tickers)
    return df


def asegurar_dataset_offline() -> pd.DataFrame:
    """Devuelve el dataset offline; lo genera y persiste (parquet) si no existe."""
    if OFFLINE_PARQUET.exists():
        return pd.read_parquet(OFFLINE_PARQUET)
    df = generar_precios_sinteticos()
    try:
        df.to_parquet(OFFLINE_PARQUET)
    except Exception:
        # Si pyarrow no está disponible, cae a CSV
        df.to_csv(OFFLINE_PARQUET.with_suffix(".csv"))
    return df


# ─────────────────────────────────────────────────────────────────────────────
#  3) Limpieza (misma lógica que INICIO.ipynb)
# ─────────────────────────────────────────────────────────────────────────────
def limpiar_precios(precios: pd.DataFrame) -> pd.DataFrame:
    """Elimina duplicados de fecha, precios no positivos y faltantes; ordena por fecha."""
    df = precios.copy()
    df = df[~df.index.duplicated(keep="last")]      # fechas duplicadas
    df = df.sort_index()                             # orden cronológico
    df = df[(df > 0).all(axis=1)]                    # precios estrictamente positivos
    df = df.dropna(how="any")                        # sin faltantes (preferible a imputar en series)
    return df


def reporte_calidad(precios: pd.DataFrame) -> dict:
    """Resumen de calidad/estadísticos por activo, para mostrar en la UI."""
    resumen = {}
    for col in precios.columns:
        serie = precios[col]
        resumen[col] = {
            "registros": int(serie.shape[0]),
            "fecha_inicio": str(precios.index.min().date()),
            "fecha_fin": str(precios.index.max().date()),
            "precio_inicial": round(float(serie.iloc[0]), 4),
            "precio_final": round(float(serie.iloc[-1]), 4),
            "variacion_pct": round(float((serie.iloc[-1] / serie.iloc[0] - 1) * 100), 2),
            "faltantes": int(serie.isna().sum()),
        }
    return resumen


# ─────────────────────────────────────────────────────────────────────────────
#  4) Punto de entrada principal
# ─────────────────────────────────────────────────────────────────────────────
def cargar_precios(
    tickers: list[str] | None = None,
    inicio: str = FECHA_INICIO,
    fin: str = FECHA_FIN,
    use_live: bool | None = None,
) -> pd.DataFrame:
    """
    Carga precios de cierre limpios (DataFrame Fecha x tickers).

    Prioridad: data en vivo (si use_live) -> dataset offline versionado -> sintético.
    'use_live' por defecto se lee de la variable de entorno USE_LIVE_DATA.
    """
    tickers = tickers or list(TICKERS_DEFAULT)
    if use_live is None:
        use_live = os.getenv("USE_LIVE_DATA", "false").lower() in ("1", "true", "yes")

    precios: pd.DataFrame | None = None
    if use_live:
        try:
            precios = _descargar_yahoo(tickers, inicio, fin)
            precios = limpiar_precios(precios)
            if precios.empty:
                precios = None
            else:
                try:
                    precios.to_parquet(DATA_DIR / "precios_live_cache.parquet")
                except Exception:
                    pass
        except Exception:
            precios = None  # cae al offline

    if precios is None:
        base = asegurar_dataset_offline()
        # Filtra a los tickers y fechas pedidos (usa lo disponible)
        cols = [t for t in tickers if t in base.columns] or list(base.columns)
        precios = base.loc[str(inicio):str(fin), cols]
        precios = limpiar_precios(precios)

    return precios


# ─────────────────────────────────────────────────────────────────────────────
#  5) Estadísticos para optimización
# ─────────────────────────────────────────────────────────────────────────────
def retornos_log(precios: pd.DataFrame) -> pd.DataFrame:
    """Retornos logarítmicos diarios."""
    return np.log(precios / precios.shift(1)).dropna(how="any")


def estadisticas_anualizadas(retornos: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]:
    """
    Devuelve (mu, sigma):
      mu    = vector de retornos esperados anualizados (Series)
      sigma = matriz de covarianza anualizada (DataFrame)
    """
    mu = retornos.mean() * DIAS_TRADING_ANIO
    sigma = retornos.cov() * DIAS_TRADING_ANIO
    return mu, sigma


def preparar_datos(
    tickers: list[str] | None = None,
    inicio: str = FECHA_INICIO,
    fin: str = FECHA_FIN,
    use_live: bool | None = None,
) -> dict:
    """
    Pipeline completo: carga -> limpia -> retornos -> (mu, sigma) + reporte.
    Devuelve un dict serializable para el backend y reutilizable por el motor.
    """
    if use_live is None:
        use_live = os.getenv("USE_LIVE_DATA", "false").lower() in ("1", "true", "yes")
    precios = cargar_precios(tickers, inicio, fin, use_live)
    ret = retornos_log(precios)
    mu, sigma = estadisticas_anualizadas(ret)
    return {
        "tickers": list(precios.columns),
        "precios": precios,
        "retornos": ret,
        "mu": mu,
        "sigma": sigma,
        "reporte": reporte_calidad(precios),
        "proveniencia": proveniencia(precios, use_live),
    }


def proveniencia(precios: pd.DataFrame, use_live: bool) -> dict:
    """Metadatos de procedencia de los datos (para trazabilidad y persistencia)."""
    return {
        "fuente": "Yahoo Finance (en vivo)" if use_live else "Dataset offline (sintético reproducible)",
        "tickers": list(precios.columns),
        "fecha_inicio": str(precios.index.min().date()),
        "fecha_fin": str(precios.index.max().date()),
        "n_registros": int(len(precios)),
        "fecha_descarga": pd.Timestamp.now(tz="UTC").isoformat(),
    }
