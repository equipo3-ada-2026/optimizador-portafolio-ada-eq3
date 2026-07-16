"""
Tests unitarios del motor (portfolio_core) — Módulo 1: datos, Markowitz, métricas.
Ejecutar:  pytest -q
Estos casos también sirven como parte de los "≥5 test cases" del informe.
"""
import numpy as np
import pandas as pd
import pytest

from portfolio_core import data, markowitz, metrics


@pytest.fixture(scope="module")
def datos():
    return data.preparar_datos(use_live=False)


# ─── TEST CASE 1: Carga y limpieza de datos ──────────────────────────────────
def test_datos_cargados_y_limpios(datos):
    precios = datos["precios"]
    assert precios.shape[0] > 500, "Debe haber datos suficientes (spec: >500 registros)"
    assert list(precios.columns) == datos["tickers"]
    assert (precios > 0).all().all(), "Todos los precios deben ser positivos"
    assert precios.isna().sum().sum() == 0, "No debe haber valores faltantes tras limpiar"
    assert precios.index.is_monotonic_increasing, "Fechas en orden cronológico"


# ─── TEST CASE 2: Estadísticos anualizados ───────────────────────────────────
def test_estadisticas_anualizadas(datos):
    mu, sigma = datos["mu"], datos["sigma"]
    assert len(mu) == len(datos["tickers"])
    assert sigma.shape == (len(mu), len(mu))
    # Σ es simétrica y PSD (diagonal positiva)
    assert np.allclose(sigma.to_numpy(), sigma.to_numpy().T)
    assert (np.diag(sigma.to_numpy()) > 0).all()


# ─── TEST CASE 3: Markowitz — restricciones de presupuesto y long-only ───────
def test_markowitz_restricciones(datos):
    res = markowitz.optimizar(datos["mu"].to_numpy(), datos["sigma"].to_numpy(), datos["tickers"])
    for clave in ("max_sharpe", "min_varianza"):
        pesos = np.array(list(res[clave]["pesos"].values()))
        assert abs(pesos.sum() - 1.0) < 1e-4, f"{clave}: los pesos deben sumar 1"
        assert (pesos >= -1e-6).all(), f"{clave}: long-only (pesos ≥ 0)"


# ─── TEST CASE 4: El máximo Sharpe domina en ratio a la mínima varianza ──────
def test_max_sharpe_es_optimo(datos):
    res = markowitz.optimizar(datos["mu"].to_numpy(), datos["sigma"].to_numpy(), datos["tickers"])
    assert res["max_sharpe"]["sharpe"] >= res["min_varianza"]["sharpe"] - 1e-6
    # La mínima varianza no puede tener menor volatilidad que... ella misma;
    # debe ser ≤ que la del máximo Sharpe.
    assert res["min_varianza"]["volatilidad"] <= res["max_sharpe"]["volatilidad"] + 1e-6


# ─── TEST CASE 5: Frontera eficiente monótona y consistente ──────────────────
def test_frontera_eficiente(datos):
    res = markowitz.optimizar(datos["mu"].to_numpy(), datos["sigma"].to_numpy(), datos["tickers"])
    fr = res["frontera"]
    assert len(fr["retornos"]) == len(fr["volatilidades"]) > 0
    # A mayor retorno objetivo, no debería disminuir la volatilidad mínima alcanzable
    rets, vols = np.array(fr["retornos"]), np.array(fr["volatilidades"])
    orden = np.argsort(rets)
    assert (np.diff(vols[orden]) >= -1e-3).all(), "La frontera debe ser (casi) monótona creciente"


# ─── TEST CASE 6: Métricas y simulación de riqueza ───────────────────────────
def test_metricas_y_riqueza(datos):
    n = len(datos["tickers"])
    w = np.repeat(1.0 / n, n)  # equiponderado
    bh = metrics.simular_buy_and_hold(w, datos["precios"])
    rb = metrics.simular_rebalanceo(w, datos["precios"], "Mensual")
    assert bh.iloc[0] == pytest.approx(metrics.CAPITAL_INICIAL, rel=1e-6)
    assert (bh > 0).all() and (rb > 0).all()
    assert -1.0 <= metrics.max_drawdown(bh) <= 0.0
    r = datos["retornos"] @ w
    assert metrics.valor_en_riesgo(r, 0.95) >= 0
    assert metrics.cvar(r, 0.95) >= metrics.valor_en_riesgo(r, 0.95) - 1e-9


# ─── TEST CASE 7: Determinismo del dataset offline ───────────────────────────
def test_dataset_offline_determinista():
    a = data.generar_precios_sinteticos(semilla=2026)
    b = data.generar_precios_sinteticos(semilla=2026)
    pd.testing.assert_frame_equal(a, b)
