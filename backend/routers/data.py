"""
Router de DATOS (Módulo 1, parte 1): carga y reporte de calidad del mercado.
"""
from __future__ import annotations

from fastapi import APIRouter

from ..engine import obtener_datos, serie_a_json, submuestreo
from ..responses import DataLoadResp
from ..schemas import ParametrosBase
from portfolio_core.config import EMPRESAS_METADATA, nombre_corto

router = APIRouter(prefix="/api/data", tags=["datos"])


@router.post("/load", response_model=DataLoadResp)
def cargar_datos(p: ParametrosBase) -> dict:
    """
    Descarga/carga precios y devuelve reporte de calidad + series de precios
    (submuestreadas) para graficar y la tabla de metadatos de empresas.
    """
    d = obtener_datos(p.tickers, p.inicio, p.fin, p.use_live)
    precios = d["precios"]
    paso = submuestreo(len(precios))

    series = {}
    for t in d["tickers"]:
        # precio normalizado a base 100 para comparar trayectorias en un solo gráfico
        base = precios[t] / precios[t].iloc[0] * 100
        series[t] = serie_a_json(base, cada=paso)

    tabla = []
    for t in d["tickers"]:
        r = d["reporte"][t]
        tabla.append({
            "ticker": t,
            "nombre": nombre_corto(t),
            "sector": EMPRESAS_METADATA.get(t, {}).get("sector", "—"),
            "bolsa": EMPRESAS_METADATA.get(t, {}).get("bolsa", "—"),
            **r,
        })

    return {
        "tickers": d["tickers"],
        "fuente": "Yahoo Finance (en vivo)" if p.use_live else "Dataset offline (sintético reproducible)",
        "proveniencia": d.get("proveniencia", {}),
        "reporte": tabla,
        "series_normalizadas": series,   # base 100
        "mu": {t: round(float(v), 6) for t, v in d["mu"].items()},
        "correlacion": _matriz_correlacion(d),
    }


def _matriz_correlacion(d: dict) -> dict:
    corr = d["retornos"].corr()
    return {
        "tickers": list(corr.columns),
        "valores": [[round(float(x), 3) for x in fila] for fila in corr.to_numpy()],
    }
