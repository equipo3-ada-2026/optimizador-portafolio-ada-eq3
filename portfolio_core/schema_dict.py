"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.schema_dict — Diccionario de datos (MongoDB + JSON + mercado)
═══════════════════════════════════════════════════════════════════════════════

Fuente única del "diccionario de datos" exigido por el curso. Lo consume:
  • el backend, para servirlo en GET /api/schema/diccionario (página "Modelo de Datos"),
  • el generador de docs/diccionario_datos.md (to_markdown()).
"""
from __future__ import annotations

from .config import EMPRESAS_METADATA


def _campo(nombre, tipo, descripcion, ejemplo=""):
    return {"nombre": nombre, "tipo": tipo, "descripcion": descripcion, "ejemplo": str(ejemplo)}


# ─── Entidades ───────────────────────────────────────────────────────────────
ENTIDADES = [
    {
        "nombre": "Corrida (MongoDB · colección 'runs')",
        "tipo": "Documento MongoDB / JSON",
        "descripcion": "Registro de cada ejecución de un módulo de optimización. "
                       "Almacén: MongoDB Atlas si hay MONGODB_URI; si no, data_cache/runs.json. "
                       "Índices: creado (desc), modulo, schema_version.",
        "campos": [
            _campo("id", "string", "Identificador único (uuid4 hex de 12 chars). En Mongo también es _id.", "c902dae30186"),
            _campo("schema_version", "int", "Versión del esquema del documento (para migraciones).", 1),
            _campo("creado", "string (ISO-8601 UTC)", "Fecha y hora de creación de la corrida.", "2026-07-16T02:20:32Z"),
            _campo("modulo", "string (enum)", "Módulo que generó la corrida: markowitz | nsga2 | dp | comparacion.", "markowitz"),
            _campo("parametros", "object", "Parámetros del request (tickers, fechas, capital, params del algoritmo).", "{tickers:[...], capital:100000}"),
            _campo("resumen", "object", "Métricas resumidas (forma según módulo).", "{sharpe:0.45, riqueza_final:478551}"),
            _campo("resultado", "object", "Payload completo (pesos, trayectorias, ranking…).", "{max_sharpe:{...}}"),
            _campo("proveniencia", "object", "Trazabilidad de los datos usados (ver entidad Proveniencia).", "{fuente:'Yahoo Finance'…}"),
        ],
    },
    {
        "nombre": "Proveniencia (embebida en Corrida y en /api/data/load)",
        "tipo": "Objeto JSON",
        "descripcion": "Metadatos de procedencia de los datos de mercado, para trazabilidad.",
        "campos": [
            _campo("fuente", "string", "Origen de los datos: Yahoo Finance (en vivo) o dataset offline.", "Yahoo Finance (en vivo)"),
            _campo("tickers", "string[]", "Símbolos efectivamente cargados.", "['FSM','BVN',…]"),
            _campo("fecha_inicio", "string (YYYY-MM-DD)", "Primera fecha del dataset cargado.", "2015-01-02"),
            _campo("fecha_fin", "string (YYYY-MM-DD)", "Última fecha del dataset cargado.", "2024-12-31"),
            _campo("n_registros", "int", "Número de filas (días de trading) del dataset.", 2609),
            _campo("fecha_descarga", "string (ISO-8601 UTC)", "Momento de carga/descarga de los datos.", "2026-07-16T02:20:32Z"),
        ],
    },
    {
        "nombre": "DatosMercado (estructuras del motor)",
        "tipo": "DataFrames / Series (pandas)",
        "descripcion": "Estructuras internas de portfolio_core.data.preparar_datos(). No se persisten; se recalculan.",
        "campos": [
            _campo("precios", "DataFrame [Fecha × tickers]", "Precios de cierre ajustados; índice = Fecha (días hábiles).", "float"),
            _campo("retornos", "DataFrame [Fecha × tickers]", "Retornos logarítmicos diarios = ln(P_t / P_{t-1}).", "float"),
            _campo("mu", "Series [tickers]", "Retorno esperado anualizado = media(retornos) × 252.", "0.152"),
            _campo("sigma", "DataFrame [tickers × tickers]", "Matriz de covarianza anualizada = cov(retornos) × 252.", "float"),
            _campo("reporte", "object", "Calidad por activo: registros, rango, precios, variación, faltantes.", "{…}"),
        ],
    },
    {
        "nombre": "Empresa (catálogo)",
        "tipo": "Objeto JSON (GET /api/catalogo/empresas)",
        "descripcion": "Metadatos del universo de activos (config.EMPRESAS_METADATA).",
        "campos": [
            _campo("ticker", "string (clave)", "Símbolo de Yahoo Finance.", "VOLCABC1.LM"),
            _campo("nombre_completo", "string", "Razón social.", "Volcan Compañía Minera S.A.A."),
            _campo("nombre_corto", "string", "Nombre corto para la UI.", "Volcan"),
            _campo("sector", "string", "Sector económico.", "Minería"),
            _campo("bolsa", "string", "Bolsa de cotización.", "BVL"),
            _campo("descripcion", "string", "Descripción breve.", "Minera peruana: zinc, plomo, plata y cobre."),
        ],
    },
    {
        "nombre": "Contratos JSON de la API (endpoints principales)",
        "tipo": "Respuestas REST",
        "descripcion": "Formas principales devueltas por los endpoints (validadas por response_model de Pydantic; ver /docs).",
        "campos": [
            _campo("/api/data/load", "object", "tickers, fuente, proveniencia, reporte[], series_normalizadas, mu, correlacion.", ""),
            _campo("/api/markowitz/optimize", "object", "frontera, individuales, max_sharpe, min_varianza, riqueza, metricas.", ""),
            _campo("/api/nsga2/optimize", "object", "frente[], representativos, convergencia, snapshots[], riqueza, metricas.", ""),
            _campo("/api/dp/optimize", "object", "grid, tabla_dp[][], politica[][], estrategias, metricas, eventos_rebalanceo.", ""),
            _campo("/api/compare/run", "object", "metodos[], ranking{por_sharpe,por_riqueza,ganador}, fechas.", ""),
            _campo("/api/complexity/run", "object", "analisis[]{algoritmo, sizes, times, teorica, ajuste}.", ""),
            _campo("/api/backtest/run", "object", "pesos, in_sample, out_sample, serie_train, serie_test, fecha_corte.", ""),
            _campo("/api/stream/{algo}", "SSE", "eventos: init(codigo) · paso(linea,consola,estado) · fin.", ""),
        ],
    },
]


def catalogo_empresas() -> list[dict]:
    """Catálogo de empresas a partir de EMPRESAS_METADATA."""
    return [{"ticker": t, **meta} for t, meta in EMPRESAS_METADATA.items()]


def diccionario() -> dict:
    """Diccionario de datos completo (para la API y la página 'Modelo de Datos')."""
    return {
        "titulo": "Diccionario de datos — Ernesto Investing AI",
        "descripcion": "Modelo de datos del sistema: documento de MongoDB, estructuras de mercado, "
                       "catálogo de empresas y contratos JSON de la API.",
        "entidades": ENTIDADES,
        "catalogo_empresas": catalogo_empresas(),
    }


def to_markdown() -> str:
    """Renderiza el diccionario a Markdown (para docs/diccionario_datos.md)."""
    d = diccionario()
    out = [f"# {d['titulo']}", "", d["descripcion"], ""]
    for ent in d["entidades"]:
        out += [f"## {ent['nombre']}", "", f"*{ent['tipo']}* — {ent['descripcion']}", "",
                "| Campo | Tipo | Descripción | Ejemplo |", "|---|---|---|---|"]
        for c in ent["campos"]:
            out.append(f"| `{c['nombre']}` | {c['tipo']} | {c['descripcion']} | {c['ejemplo']} |")
        out.append("")
    out += ["## Catálogo de empresas", "", "| Ticker | Nombre | Sector | Bolsa |", "|---|---|---|---|"]
    for e in d["catalogo_empresas"]:
        out.append(f"| `{e['ticker']}` | {e['nombre_completo']} | {e['sector']} | {e['bolsa']} |")
    out.append("")
    return "\n".join(out)
