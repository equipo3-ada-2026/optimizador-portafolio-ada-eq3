"""
Router de REPORTE PDF y BACKTESTING (valor agregado).
"""
from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from ..engine import obtener_datos, submuestreo
from ..responses import BacktestResp
from ..schemas import ParametrosComparacion, ParametrosMarkowitz
from portfolio_core import backtest, compare, report

router = APIRouter(tags=["reporte"])


@router.post("/api/backtest/run", response_model=BacktestResp)
def correr_backtest(p: ParametrosMarkowitz) -> dict:
    d = obtener_datos(p.tickers, p.inicio, p.fin, p.use_live)
    res = backtest.backtest_out_of_sample(
        d["precios"], d["tickers"], rebalanceo=p.rebalanceo, capital=p.capital)
    # submuestreo de las series
    for k in ("serie_train", "serie_test"):
        s = res[k]; paso = submuestreo(len(s["fechas"]))
        res[k] = {"fechas": s["fechas"][::paso], "valores": s["valores"][::paso]}
    return res


@router.post("/api/report/pdf")
def reporte_pdf(p: ParametrosComparacion):
    d = obtener_datos(p.tickers, p.inicio, p.fin, p.use_live)
    comp = compare.comparar_metodos(
        d["precios"], d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"],
        rebalanceo=p.rebalanceo, capital=p.capital, poblacion=p.poblacion,
        generaciones=p.generaciones, costo_transaccion=p.costo_transaccion,
        horizonte=p.horizonte, paso_grilla=p.paso_grilla, incluir_extra=p.incluir_extra)
    bt = backtest.backtest_out_of_sample(d["precios"], d["tickers"], rebalanceo=p.rebalanceo, capital=p.capital)

    datos = {
        "tickers": d["tickers"],
        "parametros": {"inicio": p.inicio, "fin": p.fin, "capital": p.capital, "rebalanceo": p.rebalanceo},
        "comparacion": {"ranking": comp["ranking"],
                        "metodos": [{"nombre": m["nombre"], "metricas": m["metricas"]} for m in comp["metodos"]]},
        "backtest": bt,
    }
    contenido = report.generar_pdf(datos)
    return StreamingResponse(
        iter([contenido]), media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=reporte_ernesto_investing_ai.pdf"})
