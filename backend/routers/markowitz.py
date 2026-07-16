"""
Router de MARKOWITZ (Módulo 1, parte 2): frontera eficiente, portafolios óptimos,
simulación de riqueza y exportación a Excel.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from ..engine import obtener_datos, serie_a_json, submuestreo
from ..exporting import dataframes_a_excel, pesos_a_df
from ..responses import MarkowitzResp
from ..schemas import ParametrosMarkowitz
from portfolio_core import markowitz, metrics
from portfolio_core import persistence

router = APIRouter(prefix="/api/markowitz", tags=["markowitz"])


def _resolver(p: ParametrosMarkowitz) -> dict:
    """Corre Markowitz completo + simulación de riqueza para el portafolio máx Sharpe."""
    d = obtener_datos(p.tickers, p.inicio, p.fin, p.use_live)
    mu, sigma = d["mu"].to_numpy(), d["sigma"].to_numpy()
    res = markowitz.optimizar(mu, sigma, d["tickers"])

    w = np.array(list(res["max_sharpe"]["pesos"].values()))
    bh = metrics.simular_buy_and_hold(w, d["precios"], p.capital)
    rb = metrics.simular_rebalanceo(w, d["precios"], p.rebalanceo, p.capital)
    paso = submuestreo(len(bh))

    resumen = metrics.resumen_portafolio(w, mu, sigma, d["retornos"], rb)
    return {
        "datos": d,
        "resultado": res,
        "riqueza": {
            "buy_hold": serie_a_json(bh, paso),
            "rebalanceo": serie_a_json(rb, paso),
            "frecuencia": p.rebalanceo,
        },
        "metricas": resumen,
    }


@router.post("/optimize", response_model=MarkowitzResp)
def optimizar(p: ParametrosMarkowitz) -> dict:
    r = _resolver(p)
    salida = {
        "tickers": r["datos"]["tickers"],
        "frontera": r["resultado"]["frontera"],
        "individuales": r["resultado"]["individuales"],
        "max_sharpe": r["resultado"]["max_sharpe"],
        "min_varianza": r["resultado"]["min_varianza"],
        "riqueza": r["riqueza"],
        "metricas": r["metricas"],
    }
    if p.guardar:
        salida["run_id"] = persistence.guardar_corrida(
            "markowitz",
            p.model_dump(),
            {"max_sharpe": salida["max_sharpe"], "min_varianza": salida["min_varianza"]},
            resumen=salida["metricas"],
            proveniencia=r["datos"].get("proveniencia"),
        )
    return salida


@router.post("/export")
def exportar(p: ParametrosMarkowitz):
    """Genera un Excel con pesos óptimos, frontera y simulación de riqueza."""
    r = _resolver(p)
    res = r["resultado"]
    fr = res["frontera"]
    riq = r["riqueza"]

    hojas = {
        "Pesos_MaxSharpe": pesos_a_df(res["max_sharpe"]["pesos"]),
        "Pesos_MinVarianza": pesos_a_df(res["min_varianza"]["pesos"]),
        "Frontera": pd.DataFrame({
            "Retorno": fr["retornos"], "Volatilidad": fr["volatilidades"], "Sharpe": fr["sharpe"],
        }),
        "Riqueza": pd.DataFrame({
            "Fecha": riq["buy_hold"]["fechas"],
            "BuyAndHold": riq["buy_hold"]["valores"],
            "Rebalanceo": riq["rebalanceo"]["valores"],
        }),
        "Metricas": pd.DataFrame([r["metricas"]]),
    }
    contenido = dataframes_a_excel(hojas)
    return StreamingResponse(
        iter([contenido]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=markowitz_portafolio.xlsx"},
    )
