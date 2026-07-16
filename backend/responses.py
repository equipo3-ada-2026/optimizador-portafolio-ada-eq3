"""
Modelos Pydantic de RESPUESTA (contratos de salida de la API).

Documentan el esquema en /docs (OpenAPI) y validan las respuestas. Se usa
`extra="allow"` para conservar cualquier campo adicional (los payloads anidados
pesados —snapshots, tabla_dp, frontera— se tipan de forma tolerante).
"""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class _Base(BaseModel):
    model_config = ConfigDict(extra="allow")


class ConfigResp(_Base):
    proyecto: str
    subtitulo: str
    disclaimer: str
    tickers_default: list[str]
    fecha_inicio: str
    fecha_fin: str
    capital_inicial: float
    params: dict
    frecuencias: list[str]
    frecuencia_default: str


class DataLoadResp(_Base):
    tickers: list[str]
    fuente: str
    proveniencia: dict
    reporte: list[dict]
    series_normalizadas: dict
    mu: dict
    correlacion: dict


class MarkowitzResp(_Base):
    tickers: list[str]
    frontera: dict
    individuales: dict
    max_sharpe: dict
    min_varianza: dict
    riqueza: dict
    metricas: dict
    run_id: str | None = None


class NSGA2Resp(_Base):
    tickers: list[str]
    frente: list[dict]
    representativos: dict
    convergencia: dict
    snapshots: list[dict]
    markowitz_frontera: dict
    riqueza: dict
    metricas: dict
    parametros: dict
    run_id: str | None = None


class DPResp(_Base):
    tickers: list[str]
    grid: list[float]
    tabla_dp: list[list[float]]
    politica: list[list[float]]
    trayectoria_dp: list[float]
    eventos_rebalanceo: list[dict]
    estrategias: dict
    metricas: dict
    parametros: dict
    run_id: str | None = None


class CompareResp(_Base):
    tickers: list[str]
    fechas: list[str]
    metodos: list[dict]
    ranking: dict
    parametros: dict
    run_id: str | None = None


class ComplexityResp(_Base):
    analisis: list[dict]


class BacktestResp(_Base):
    tickers: list[str]
    fecha_corte: str
    fraccion_train: float
    pesos: dict
    in_sample: dict
    out_sample: dict
    serie_train: dict
    serie_test: dict


class AdvisorContextResp(_Base):
    contexto: dict
    resumen: str
    fuente: str
    modelo: str | None = None


class AdvisorAnswerResp(_Base):
    respuesta: str
    fuente: str
    modelo: str | None = None


class RunsListResp(_Base):
    corridas: list[dict]


class DiccionarioResp(_Base):
    titulo: str
    descripcion: str
    entidades: list[dict]
    catalogo_empresas: list[dict]


class CatalogoResp(_Base):
    empresas: list[dict]
