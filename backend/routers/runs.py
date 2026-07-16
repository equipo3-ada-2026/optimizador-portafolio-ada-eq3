"""
Router de HISTORIAL: lista y recupera corridas guardadas (MongoDB Atlas o JSON local).
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from ..responses import RunsListResp
from portfolio_core import persistence

router = APIRouter(prefix="/api/runs", tags=["historial"])


@router.get("", response_model=RunsListResp)
def listar(limite: int = 50) -> dict:
    return {"corridas": persistence.listar_corridas(limite)}


@router.get("/{run_id}")
def obtener(run_id: str) -> dict:
    doc = persistence.obtener_corrida(run_id)
    if doc is None:
        raise HTTPException(status_code=404, detail="Corrida no encontrada")
    return doc
