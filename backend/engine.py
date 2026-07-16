"""
═══════════════════════════════════════════════════════════════════════════════
  backend.engine — Puente cacheado entre el backend y portfolio_core
═══════════════════════════════════════════════════════════════════════════════

Prepara los datos una sola vez por combinación (tickers, fechas, fuente) y los
reutiliza entre endpoints, evitando recomputar retornos/covarianzas en cada
petición. Ofrece además utilidades de serialización de series temporales.
"""
from __future__ import annotations

import pandas as pd

from portfolio_core import data as core_data

# Caché simple en memoria: clave -> dict de preparar_datos()
_CACHE: dict[str, dict] = {}
_MAX_CACHE = 16


def _clave(tickers: list[str], inicio: str, fin: str, use_live: bool) -> str:
    return f"{','.join(tickers)}|{inicio}|{fin}|{int(use_live)}"


def obtener_datos(tickers: list[str] | None, inicio: str, fin: str,
                  use_live: bool = False) -> dict:
    """Devuelve el paquete preparado (precios, retornos, mu, sigma, reporte), cacheado."""
    tickers = tickers or list(core_data.TICKERS_DEFAULT)
    clave = _clave(tickers, inicio, fin, use_live)
    if clave not in _CACHE:
        if len(_CACHE) >= _MAX_CACHE:
            _CACHE.pop(next(iter(_CACHE)))
        _CACHE[clave] = core_data.preparar_datos(tickers, inicio, fin, use_live)
    return _CACHE[clave]


def serie_a_json(serie: pd.Series, cada: int = 1) -> dict:
    """Convierte una Series temporal a {fechas: [...], valores: [...]}, con submuestreo opcional."""
    s = serie.iloc[::cada]
    return {
        "fechas": [d.strftime("%Y-%m-%d") for d in s.index],
        "valores": [round(float(v), 4) for v in s.to_numpy()],
    }


def submuestreo(n: int, objetivo: int = 400) -> int:
    """Paso de submuestreo para no enviar más de ~'objetivo' puntos al frontend."""
    return max(1, n // objetivo)
