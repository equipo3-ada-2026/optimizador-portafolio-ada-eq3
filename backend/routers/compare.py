"""
Router del MÓDULO 4 — Comparación cruzada de métodos.
Overlay de riqueza, barras de métricas, tabla resumen, ranking automático y
exportación a Excel con una hoja por método.
"""
from __future__ import annotations

import pandas as pd
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from ..engine import obtener_datos, submuestreo
from ..exporting import dataframes_a_excel, pesos_a_df
from ..responses import CompareResp
from ..schemas import ParametrosComparacion
from portfolio_core import compare, persistence

router = APIRouter(prefix="/api/compare", tags=["comparacion"])


def _resolver(p: ParametrosComparacion) -> dict:
    d = obtener_datos(p.tickers, p.inicio, p.fin, p.use_live)
    return compare.comparar_metodos(
        d["precios"], d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"],
        rebalanceo=p.rebalanceo, capital=p.capital, poblacion=p.poblacion,
        generaciones=p.generaciones, costo_transaccion=p.costo_transaccion,
        horizonte=p.horizonte, paso_grilla=p.paso_grilla, incluir_extra=p.incluir_extra,
    )


@router.post("/run", response_model=CompareResp)
def ejecutar(p: ParametrosComparacion) -> dict:
    res = _resolver(p)
    # Submuestreo de las series para el frontend
    paso = submuestreo(len(res["fechas"]))
    res["fechas"] = res["fechas"][::paso]
    for m in res["metodos"]:
        m["serie"] = m["serie"][::paso]
    res["run_id"] = persistence.guardar_corrida(
        "comparacion", p.model_dump(),
        {"ranking": res["ranking"]},
        resumen={m["nombre"]: m["metricas"] for m in res["metodos"]},
        proveniencia=obtener_datos(p.tickers, p.inicio, p.fin, p.use_live).get("proveniencia"),
    )
    return res


@router.post("/export")
def exportar(p: ParametrosComparacion):
    res = _resolver(p)
    # Hoja resumen de métricas
    resumen = pd.DataFrame([{"Metodo": m["nombre"], **m["metricas"]} for m in res["metodos"]])
    # Hoja de riqueza superpuesta
    riqueza = {"Fecha": res["fechas"]}
    for m in res["metodos"]:
        riqueza[m["nombre"][:28]] = m["serie"]
    hojas = {"Resumen": resumen, "Riqueza": pd.DataFrame(riqueza)}
    # Una hoja de pesos por método (si tiene)
    for m in res["metodos"]:
        if m["pesos"]:
            hojas[f"Pesos_{m['tipo']}"[:31]] = pesos_a_df(m["pesos"])
    contenido = dataframes_a_excel(hojas)
    return StreamingResponse(
        iter([contenido]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=comparacion_metodos.xlsx"},
    )
