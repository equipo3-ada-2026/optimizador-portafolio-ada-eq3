"""
Tests del diseño de datos (Fase 2): documento de corrida tipado/versionado,
proveniencia, diccionario de datos y catálogo de empresas.
"""
from fastapi.testclient import TestClient

from backend.main import app
from portfolio_core import data, persistence, schema_dict

c = TestClient(app)


def test_proveniencia_en_preparar_datos():
    d = data.preparar_datos(use_live=False)
    prov = d["proveniencia"]
    for campo in ("fuente", "tickers", "fecha_inicio", "fecha_fin", "n_registros", "fecha_descarga"):
        assert campo in prov
    assert prov["n_registros"] > 500


def test_corrida_tipada_y_versionada():
    rid = persistence.guardar_corrida("markowitz", {"a": 1}, {"x": 2}, resumen={"sharpe": 0.4},
                                      proveniencia={"fuente": "test"})
    doc = persistence.obtener_corrida(rid)
    assert doc["schema_version"] == persistence.SCHEMA_VERSION
    assert doc["modulo"] == "markowitz"
    assert doc["proveniencia"]["fuente"] == "test"


def test_diccionario_datos_endpoint():
    j = c.get("/api/schema/diccionario").json()
    assert len(j["entidades"]) >= 4
    assert len(j["catalogo_empresas"]) == 5
    # cada entidad tiene campos con nombre/tipo/descripcion
    for ent in j["entidades"]:
        for campo in ent["campos"]:
            assert {"nombre", "tipo", "descripcion"} <= set(campo)


def test_catalogo_empresas_endpoint():
    j = c.get("/api/catalogo/empresas").json()
    assert len(j["empresas"]) == 5
    assert all("nombre_completo" in e and "ticker" in e for e in j["empresas"])


def test_diccionario_markdown():
    md = schema_dict.to_markdown()
    assert "Diccionario de datos" in md and "| Campo | Tipo |" in md
