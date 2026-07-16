"""
Modelos Pydantic (contratos de la API). Compartidos por routers y validación.
"""
from __future__ import annotations

from pydantic import BaseModel, Field

from portfolio_core.config import (
    CAPITAL_INICIAL,
    FECHA_FIN,
    FECHA_INICIO,
    FRECUENCIA_DEFAULT,
    TICKERS_DEFAULT,
)


class ParametrosBase(BaseModel):
    """Parámetros comunes de datos que envía el sidebar del frontend."""
    tickers: list[str] = Field(default_factory=lambda: list(TICKERS_DEFAULT))
    inicio: str = FECHA_INICIO
    fin: str = FECHA_FIN
    capital: float = CAPITAL_INICIAL
    use_live: bool = False


class ParametrosMarkowitz(ParametrosBase):
    rebalanceo: str = FRECUENCIA_DEFAULT
    guardar: bool = False  # persistir la corrida en el historial


class ParametrosNSGA2(ParametrosBase):
    poblacion: int = 100
    generaciones: int = 80
    prob_cruce: float = 0.9
    prob_mutacion: float = 0.2
    rebalanceo: str = FRECUENCIA_DEFAULT
    guardar: bool = False


class ParametrosDP(ParametrosBase):
    costo_transaccion: float = 0.001
    horizonte: int = 12
    paso_grilla: float = 0.10
    guardar: bool = False


class ParametrosComparacion(ParametrosBase):
    rebalanceo: str = FRECUENCIA_DEFAULT
    poblacion: int = 80
    generaciones: int = 60
    costo_transaccion: float = 0.001
    horizonte: int = 12
    paso_grilla: float = 0.10
    incluir_extra: bool = True


class ParametrosAsesor(ParametrosBase):
    pregunta: str = ""
    contexto: dict = Field(default_factory=dict)
