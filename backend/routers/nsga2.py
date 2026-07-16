"""
Router del MÓDULO 2 — NSGA-II (Algoritmo Genético multiobjetivo).
Devuelve el frente de Pareto, 3 portafolios representativos, convergencia
(hypervolume/IGD), snapshots para animación, y simulación de riqueza.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from ..engine import obtener_datos, serie_a_json, submuestreo
from ..exporting import dataframes_a_excel, pesos_a_df
from ..responses import NSGA2Resp
from ..schemas import ParametrosNSGA2
from portfolio_core import markowitz, metrics, nsga2, persistence

router = APIRouter(prefix="/api/nsga2", tags=["nsga2"])


def _resolver(p: ParametrosNSGA2) -> dict:
    d = obtener_datos(p.tickers, p.inicio, p.fin, p.use_live)
    mu, sigma = d["mu"].to_numpy(), d["sigma"].to_numpy()

    # Frontera de Markowitz como referencia (para IGD y para superponer en el gráfico)
    fr = markowitz.frontera_eficiente(mu, sigma, 80)
    ref = list(zip(fr["volatilidades"], fr["retornos"]))

    res = nsga2.optimizar_nsga2(
        mu, sigma, d["tickers"],
        poblacion=p.poblacion, generaciones=p.generaciones,
        prob_cruce=p.prob_cruce, prob_mutacion=p.prob_mutacion,
        frente_referencia=ref,
    )

    # Simulación de riqueza con el portafolio GA de máximo Sharpe
    w = np.array(list(res["representativos"]["max_sharpe"]["pesos"].values()))
    bh = metrics.simular_buy_and_hold(w, d["precios"], p.capital)
    rb = metrics.simular_rebalanceo(w, d["precios"], p.rebalanceo, p.capital)
    paso = submuestreo(len(bh))

    return {
        "datos": d, "res": res, "markowitz_frontera": fr,
        "riqueza": {"buy_hold": serie_a_json(bh, paso), "rebalanceo": serie_a_json(rb, paso), "frecuencia": p.rebalanceo},
        "metricas": metrics.resumen_portafolio(w, mu, sigma, d["retornos"], rb),
    }


@router.post("/optimize", response_model=NSGA2Resp)
def optimizar(p: ParametrosNSGA2) -> dict:
    r = _resolver(p)
    salida = {
        "tickers": r["res"]["tickers"],
        "frente": r["res"]["frente"],
        "representativos": r["res"]["representativos"],
        "convergencia": r["res"]["convergencia"],
        "snapshots": r["res"]["snapshots"],
        "markowitz_frontera": r["markowitz_frontera"],
        "riqueza": r["riqueza"],
        "metricas": r["metricas"],
        "parametros": r["res"]["parametros"],
    }
    if p.guardar:
        salida["run_id"] = persistence.guardar_corrida(
            "nsga2", p.model_dump(),
            {"representativos": r["res"]["representativos"]}, resumen=salida["metricas"],
            proveniencia=r["datos"].get("proveniencia"),
        )
    return salida


@router.post("/export")
def exportar(p: ParametrosNSGA2):
    r = _resolver(p)
    res = r["res"]
    frente_df = pd.DataFrame([
        {"Retorno": f["retorno"], "Volatilidad": f["volatilidad"], "Sharpe": f["sharpe"],
         **{f"w_{t}": v for t, v in f["pesos"].items()}}
        for f in res["frente"]
    ])
    hojas = {"Frente_Pareto": frente_df}
    for nombre, port in res["representativos"].items():
        hojas[f"Port_{nombre}"] = pesos_a_df(port["pesos"])
    conv = res["convergencia"]
    hojas["Convergencia"] = pd.DataFrame({
        "Generacion": conv["generaciones"], "Hypervolume": conv["hypervolume"], "IGD": conv["igd"],
    })
    contenido = dataframes_a_excel(hojas)
    return StreamingResponse(
        iter([contenido]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=nsga2_pareto.xlsx"},
    )
