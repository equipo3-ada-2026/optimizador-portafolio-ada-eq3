"""
Router de ANÁLISIS DE COMPLEJIDAD empírica (valor agregado).
Mide tiempos de ejecución vs. tamaño y ajusta el orden de complejidad.
"""
from __future__ import annotations

from fastapi import APIRouter

from ..engine import obtener_datos
from ..responses import ComplexityResp
from ..schemas import ParametrosBase
from portfolio_core import complexity

router = APIRouter(prefix="/api/complexity", tags=["complejidad"])


@router.post("/run", response_model=ComplexityResp)
def analizar(p: ParametrosBase) -> dict:
    d = obtener_datos(p.tickers, p.inicio, p.fin, p.use_live)
    return complexity.analisis_completo(d["precios"], d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"])
