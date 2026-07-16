"""
Router del MÓDULO 3 — Programación Dinámica (rebalanceo de Bellman).
Devuelve la tabla DP (heatmap), la política, las 3 estrategias comparadas,
el timeline de rebalanceos y las métricas.
"""
from __future__ import annotations

import pandas as pd
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from ..engine import obtener_datos, submuestreo
from ..exporting import dataframes_a_excel
from ..responses import DPResp
from ..schemas import ParametrosDP
from portfolio_core import dp, persistence

router = APIRouter(prefix="/api/dp", tags=["dp"])


def _resolver(p: ParametrosDP) -> dict:
    d = obtener_datos(p.tickers, p.inicio, p.fin, p.use_live)
    res = dp.optimizar_dp(
        d["precios"], d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"],
        horizonte=p.horizonte, costo_transaccion=p.costo_transaccion,
        paso_grilla=p.paso_grilla, capital=p.capital,
    )
    # submuestreo de las series diarias para el frontend
    paso = submuestreo(len(res["estrategias"]["dp"]["fechas"]))
    for k, s in res["estrategias"].items():
        res["estrategias"][k] = {"fechas": s["fechas"][::paso], "valores": s["valores"][::paso]}
    return res


@router.post("/optimize", response_model=DPResp)
def optimizar(p: ParametrosDP) -> dict:
    res = _resolver(p)
    if p.guardar:
        res["run_id"] = persistence.guardar_corrida(
            "dp", p.model_dump(), {"trayectoria": res["trayectoria_dp"]}, resumen=res["metricas"]["dp"],
            proveniencia=obtener_datos(p.tickers, p.inicio, p.fin, p.use_live).get("proveniencia"),
        )
    return res


@router.post("/export")
def exportar(p: ParametrosDP):
    res = _resolver(p)
    grid = res["grid"]
    tabla = pd.DataFrame(res["tabla_dp"], columns=[f"a={a}" for a in grid])
    tabla.insert(0, "Periodo", range(len(res["tabla_dp"])))
    estr = res["estrategias"]
    riqueza = pd.DataFrame({
        "Fecha": estr["dp"]["fechas"],
        "BuyAndHold": estr["buy_hold"]["valores"],
        "DP_Optimizado": estr["dp"]["valores"],
        "Siempre_Rebalancear": estr["siempre"]["valores"],
    })
    metr = pd.DataFrame(res["metricas"]).T.reset_index().rename(columns={"index": "Estrategia"})
    hojas = {"Tabla_DP": tabla, "Riqueza": riqueza, "Metricas": metr}
    contenido = dataframes_a_excel(hojas)
    return StreamingResponse(
        iter([contenido]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=dp_rebalanceo.xlsx"},
    )
