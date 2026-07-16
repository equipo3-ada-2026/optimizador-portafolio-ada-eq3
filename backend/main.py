"""
═══════════════════════════════════════════════════════════════════════════════
  Ernesto Investing AI — API (FastAPI)
═══════════════════════════════════════════════════════════════════════════════

Expone el motor portfolio_core (Markowitz, NSGA-II, DP, comparación, asesor IA,
reportes y complejidad) vía REST para el frontend React. Los routers se cargan
de forma tolerante: si un módulo aún no existe, la API arranca igualmente.

Ejecutar en desarrollo:
    uvicorn backend.main:app --reload --port 8000
"""
from __future__ import annotations

import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .responses import ConfigResp

from portfolio_core.config import (
    DISCLAIMER,
    NOMBRE_PROYECTO,
    PARAMS,
    SUBTITULO_PROYECTO,
    TICKERS_DEFAULT,
    FRECUENCIAS_REBALANCEO,
    FRECUENCIA_DEFAULT,
    CAPITAL_INICIAL,
    FECHA_INICIO,
    FECHA_FIN,
)

load_dotenv()

app = FastAPI(
    title=f"{NOMBRE_PROYECTO} API",
    description=SUBTITULO_PROYECTO,
    version="0.1.0",
)

# ─── CORS ────────────────────────────────────────────────────────────────────
origins = [o.strip() for o in os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
).split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"https://.*\.(vercel\.app|github\.io|onrender\.com)",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Metadatos del sistema (para inicializar el sidebar del frontend) ─────────
@app.get("/")
def raiz() -> dict:
    return {"proyecto": NOMBRE_PROYECTO, "estado": "ok", "docs": "/docs"}


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/config", response_model=ConfigResp)
def config() -> dict:
    """Configuración por defecto que consume el frontend al iniciar."""
    return {
        "proyecto": NOMBRE_PROYECTO,
        "subtitulo": SUBTITULO_PROYECTO,
        "disclaimer": DISCLAIMER,
        "tickers_default": list(TICKERS_DEFAULT),
        "fecha_inicio": FECHA_INICIO,
        "fecha_fin": FECHA_FIN,
        "capital_inicial": CAPITAL_INICIAL,
        "params": PARAMS,
        "frecuencias": list(FRECUENCIAS_REBALANCEO.keys()),
        "frecuencia_default": FRECUENCIA_DEFAULT,
    }


# ─── Carga tolerante de routers ──────────────────────────────────────────────
def _incluir(nombre_modulo: str) -> None:
    try:
        modulo = __import__(f"backend.routers.{nombre_modulo}", fromlist=["router"])
        app.include_router(modulo.router)
    except Exception as exc:  # pragma: no cover
        print(f"[aviso] router '{nombre_modulo}' no cargado: {exc}")


for _r in ["data", "markowitz", "nsga2", "dp", "compare", "extra",
           "complexity", "advisor", "report", "runs", "stream", "schema"]:
    _incluir(_r)
