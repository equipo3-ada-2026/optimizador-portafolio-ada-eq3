"""
Router de EJECUCIÓN PASO A PASO (SSE).

Transmite, vía Server-Sent Events, la ejecución de cada algoritmo: primero un
evento 'init' con el listado de código, luego un evento por cada paso (línea
resaltada + consola + estado) y finalmente 'fin'. El frontend lo consume con
EventSource (GET) para visualizar la ejecución en vivo.
"""
from __future__ import annotations

import asyncio
import json

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse

from ..engine import obtener_datos
from portfolio_core import markowitz, tracing
from portfolio_core.config import FECHA_FIN, FECHA_INICIO

router = APIRouter(prefix="/api/stream", tags=["paso-a-paso"])

_DELAYS = {"lento": 0.6, "medio": 0.25, "rapido": 0.08}


def _tickers(t: str | None) -> list[str] | None:
    return [s.strip() for s in t.split(",") if s.strip()] if t else None


async def _sse(pasos, codigo: list[str], delay: float):
    """Serializa los pasos a formato SSE con retardo entre ellos (efecto 'en vivo')."""
    yield f"data: {json.dumps({'tipo': 'init', 'codigo': codigo}, ensure_ascii=False)}\n\n"
    try:
        for ev in pasos:
            yield f"data: {json.dumps(ev, ensure_ascii=False)}\n\n"
            await asyncio.sleep(delay)
    except Exception as exc:  # pragma: no cover
        yield f"data: {json.dumps({'tipo': 'error', 'mensaje': str(exc)})}\n\n"
    yield f"data: {json.dumps({'tipo': 'fin'})}\n\n"


_HEADERS = {"Cache-Control": "no-cache", "X-Accel-Buffering": "no", "Connection": "keep-alive"}


@router.get("/markowitz")
async def stream_markowitz(
    tickers: str | None = None, inicio: str = FECHA_INICIO, fin: str = FECHA_FIN,
    use_live: bool = False, n: int = 40, velocidad: str = "medio",
):
    d = obtener_datos(_tickers(tickers), inicio, fin, use_live)
    pasos = tracing.pasos_markowitz(d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"], n=n)
    return StreamingResponse(_sse(pasos, tracing.CODIGO["markowitz"], _DELAYS.get(velocidad, 0.25)),
                             media_type="text/event-stream", headers=_HEADERS)


@router.get("/nsga2")
async def stream_nsga2(
    tickers: str | None = None, inicio: str = FECHA_INICIO, fin: str = FECHA_FIN, use_live: bool = False,
    poblacion: int = Query(80, ge=8, le=300), generaciones: int = Query(60, ge=10, le=200),
    prob_cruce: float = 0.9, prob_mutacion: float = 0.2, velocidad: str = "medio",
):
    d = obtener_datos(_tickers(tickers), inicio, fin, use_live)
    mu, sigma = d["mu"].to_numpy(), d["sigma"].to_numpy()
    fr = markowitz.frontera_eficiente(mu, sigma, 60)
    ref = list(zip(fr["volatilidades"], fr["retornos"]))
    pasos = tracing.pasos_nsga2(mu, sigma, d["tickers"], poblacion=poblacion, generaciones=generaciones,
                                prob_cruce=prob_cruce, prob_mutacion=prob_mutacion, frente_referencia=ref)
    return StreamingResponse(_sse(pasos, tracing.CODIGO["nsga2"], _DELAYS.get(velocidad, 0.25)),
                             media_type="text/event-stream", headers=_HEADERS)


@router.get("/dp")
async def stream_dp(
    tickers: str | None = None, inicio: str = FECHA_INICIO, fin: str = FECHA_FIN, use_live: bool = False,
    horizonte: int = Query(12, ge=4, le=52), costo_transaccion: float = 0.001,
    paso_grilla: float = 0.10, velocidad: str = "medio",
):
    d = obtener_datos(_tickers(tickers), inicio, fin, use_live)
    pasos = tracing.pasos_dp(d["precios"], d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"],
                             horizonte=horizonte, costo_transaccion=costo_transaccion, paso_grilla=paso_grilla)
    return StreamingResponse(_sse(pasos, tracing.CODIGO["dp"], _DELAYS.get(velocidad, 0.25)),
                             media_type="text/event-stream", headers=_HEADERS)


@router.get("/branch_and_bound")
async def stream_bb(
    tickers: str | None = None, inicio: str = FECHA_INICIO, fin: str = FECHA_FIN, use_live: bool = False,
    k: int = Query(3, ge=1, le=5), velocidad: str = "medio",
):
    d = obtener_datos(_tickers(tickers), inicio, fin, use_live)
    pasos = tracing.pasos_branch_and_bound(d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"], K=k)
    return StreamingResponse(_sse(pasos, tracing.CODIGO["branch_and_bound"], _DELAYS.get(velocidad, 0.25)),
                             media_type="text/event-stream", headers=_HEADERS)


@router.get("/simulated_annealing")
async def stream_sa(
    tickers: str | None = None, inicio: str = FECHA_INICIO, fin: str = FECHA_FIN, use_live: bool = False,
    velocidad: str = "medio",
):
    d = obtener_datos(_tickers(tickers), inicio, fin, use_live)
    pasos = tracing.pasos_simulated_annealing(d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"])
    return StreamingResponse(_sse(pasos, tracing.CODIGO["simulated_annealing"], _DELAYS.get(velocidad, 0.25)),
                             media_type="text/event-stream", headers=_HEADERS)
