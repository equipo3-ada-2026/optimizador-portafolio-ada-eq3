"""
Utilidades de exportación a Excel (.xlsx) con openpyxl. Devuelven bytes listos
para servir con StreamingResponse desde los routers.
"""
from __future__ import annotations

import io

import pandas as pd


def dataframes_a_excel(hojas: dict[str, pd.DataFrame]) -> bytes:
    """Serializa un dict {nombre_hoja: DataFrame} a un archivo .xlsx en memoria."""
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for nombre, df in hojas.items():
            df.to_excel(writer, sheet_name=nombre[:31], index=False)
    buffer.seek(0)
    return buffer.getvalue()


def pesos_a_df(pesos: dict[str, float], etiqueta: str = "Peso") -> pd.DataFrame:
    return pd.DataFrame({"Activo": list(pesos.keys()), etiqueta: list(pesos.values())})
