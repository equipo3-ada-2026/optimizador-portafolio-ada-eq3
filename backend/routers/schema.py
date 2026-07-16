"""
Router de MODELO DE DATOS: sirve el diccionario de datos y el catálogo de empresas.
"""
from __future__ import annotations

from fastapi import APIRouter

from ..responses import CatalogoResp, DiccionarioResp
from portfolio_core import schema_dict

router = APIRouter(prefix="/api", tags=["modelo-datos"])


@router.get("/schema/diccionario", response_model=DiccionarioResp)
def diccionario() -> dict:
    """Diccionario de datos completo (entidades, campos y catálogo de empresas)."""
    return schema_dict.diccionario()


@router.get("/catalogo/empresas", response_model=CatalogoResp)
def catalogo() -> dict:
    """Catálogo del universo de activos (metadatos de las empresas)."""
    return {"empresas": schema_dict.catalogo_empresas()}
