"""
Router del ASESOR IA (Google Gemini con fallback).
Construye el contexto ejecutando una comparación de métodos y responde consultas
en lenguaje natural sobre los resultados.
"""
from __future__ import annotations

from fastapi import APIRouter

from ..engine import obtener_datos
from ..responses import AdvisorAnswerResp, AdvisorContextResp
from ..schemas import ParametrosAsesor, ParametrosBase
from portfolio_core import advisor, compare

router = APIRouter(prefix="/api/advisor", tags=["asesor"])


def _construir_contexto(p: ParametrosBase) -> dict:
    d = obtener_datos(p.tickers, p.inicio, p.fin, p.use_live)
    comp = compare.comparar_metodos(
        d["precios"], d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"],
        poblacion=60, generaciones=40,
    )
    return {
        "ranking": comp["ranking"],
        "metodos": [{"nombre": m["nombre"], "metricas": m["metricas"], "pesos": m["pesos"]} for m in comp["metodos"]],
    }


@router.post("/context", response_model=AdvisorContextResp)
def contexto(p: ParametrosBase) -> dict:
    ctx = _construir_contexto(p)
    inicial = advisor.asesorar(ctx, "")
    return {"contexto": ctx, "resumen": inicial["respuesta"], "fuente": inicial["fuente"], "modelo": inicial["modelo"]}


@router.post("/ask", response_model=AdvisorAnswerResp)
def preguntar(p: ParametrosAsesor) -> dict:
    ctx = p.contexto or _construir_contexto(p)
    r = advisor.asesorar(ctx, p.pregunta)
    return r
