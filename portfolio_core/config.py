"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.config — Configuración global compartida del sistema
═══════════════════════════════════════════════════════════════════════════════

Fuente única de verdad para tickers, metadatos, parámetros por defecto y rangos.
Reutilizado por el motor, el backend (FastAPI) y los notebooks. Estos valores
provienen de la especificación oficial del proyecto (Semana 14).
"""
from __future__ import annotations

# ─── Ventana temporal y capital (spec oficial) ───────────────────────────────
FECHA_INICIO = "2015-01-01"
FECHA_FIN = "2024-12-31"
CAPITAL_INICIAL = 100_000  # USD

# Días de trading por año (anualización de retornos/volatilidad)
DIAS_TRADING_ANIO = 252

# Tasa libre de riesgo anual usada en Sharpe/Sortino (aprox. T-bill)
TASA_LIBRE_RIESGO = 0.03

# ─── Universo de activos: 5 mineras con operaciones en Perú (spec oficial) ────
TICKERS_DEFAULT = ["FSM", "VOLCABC1.LM", "ABX.TO", "BVN", "BHP"]

# Metadatos: clave = ticker de Yahoo Finance (el que se usa para descargar)
EMPRESAS_METADATA = {
    "FSM": {
        "nombre_completo": "Fortuna Silver Mines Inc.",
        "nombre_corto": "Fortuna Silver",
        "sector": "Minería",
        "bolsa": "NYSE",
        "descripcion": "Productora de plata y oro con operaciones en Perú",
    },
    "VOLCABC1.LM": {
        "nombre_completo": "Volcan Compañía Minera S.A.A.",
        "nombre_corto": "Volcan",
        "sector": "Minería",
        "bolsa": "BVL",
        "descripcion": "Minera peruana: zinc, plomo, plata y cobre",
    },
    "ABX.TO": {
        "nombre_completo": "Barrick Gold Corporation",
        "nombre_corto": "Barrick Gold",
        "sector": "Minería",
        "bolsa": "TSX",
        "descripcion": "Una de las mayores productoras de oro del mundo, con operaciones en Perú",
    },
    "BVN": {
        "nombre_completo": "Compañía de Minas Buenaventura S.A.A.",
        "nombre_corto": "Buenaventura",
        "sector": "Minería",
        "bolsa": "NYSE",
        "descripcion": "Principal productora de metales preciosos del Perú",
    },
    "BHP": {
        "nombre_completo": "BHP Group Limited",
        "nombre_corto": "BHP",
        "sector": "Minería",
        "bolsa": "NYSE",
        "descripcion": "Minera diversificada con operaciones en Perú",
    },
}


def nombre_corto(ticker: str) -> str:
    """Devuelve el nombre corto legible del ticker, o el propio ticker si no hay metadato."""
    return EMPRESAS_METADATA.get(ticker, {}).get("nombre_corto", ticker)


# ─── Parámetros por defecto y rangos de los algoritmos (spec: sidebar) ────────
PARAMS = {
    # NSGA-II (Algoritmo Genético)
    "nsga2_poblacion": {"default": 100, "min": 50, "max": 300, "step": 10},
    "nsga2_generaciones": {"default": 80, "min": 30, "max": 200, "step": 10},
    "nsga2_prob_cruce": {"default": 0.9, "min": 0.5, "max": 1.0, "step": 0.05},
    "nsga2_prob_mutacion": {"default": 0.2, "min": 0.05, "max": 0.5, "step": 0.05},
    # Programación Dinámica (rebalanceo)
    "dp_costo_transaccion": {"default": 0.001, "min": 0.0001, "max": 0.01, "step": 0.0001},
    "dp_horizonte": {"default": 12, "min": 4, "max": 52, "step": 1},
    "dp_paso_grilla": {"default": 0.10, "min": 0.02, "max": 0.20, "step": 0.02},
}

# Frecuencia de rebalanceo -> nº de días de trading aproximado por periodo
FRECUENCIAS_REBALANCEO = {
    "Semanal": 5,
    "Mensual": 21,
    "Trimestral": 63,
}
FRECUENCIA_DEFAULT = "Mensual"

# Nº de puntos de la frontera eficiente de Markowitz (spec: 200)
FRONTERA_N_PUNTOS = 200

# ─── Branding (spec: paleta corporativa) ─────────────────────────────────────
COLORES = {
    "fondo": "#FFFFFF",
    "azul": "#1F3864",
    "granate": "#800000",
    "dorado": "#C5961A",
    # paleta categórica para series de activos (derivada, accesible)
    "serie": ["#1F3864", "#800000", "#C5961A", "#2E7D6B", "#6A4C93"],
}

# Disclaimer académico obligatorio (spec)
DISCLAIMER = (
    "Los datos y resultados son simulaciones con fines académicos y no "
    "constituyen asesoría de inversión."
)

# Nombre del proyecto (branding oficial de las indicaciones)
NOMBRE_PROYECTO = "Ernesto Investing AI"
SUBTITULO_PROYECTO = (
    "Sistema Web de Optimización de Portafolio de Inversión Bursátil usando IA"
)
