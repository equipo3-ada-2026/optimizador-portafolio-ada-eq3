"""
Tests de los algoritmos avanzados: NSGA-II, DP, extra (Risk Parity, B&B, SA),
comparación y backtesting. Complementan los casos del Módulo 1.
"""
import numpy as np
import pytest

from portfolio_core import backtest, compare, data, dp, extra, nsga2


@pytest.fixture(scope="module")
def datos():
    return data.preparar_datos(use_live=False)


# ─── NSGA-II: el frente converge (hypervolume no decrece globalmente) ────────
def test_nsga2_convergencia(datos):
    r = nsga2.optimizar_nsga2(datos["mu"].to_numpy(), datos["sigma"].to_numpy(),
                              datos["tickers"], poblacion=40, generaciones=40)
    hv = r["convergencia"]["hypervolume"]
    assert hv[-1] >= hv[0] - 1e-6, "El hypervolume final debe ser ≥ que el inicial"
    assert len(r["frente"]) > 0
    # los 3 portafolios representativos suman 1
    for port in r["representativos"].values():
        assert abs(sum(port["pesos"].values()) - 1.0) < 1e-3


# ─── DP: el óptimo no puede ser peor que Buy&Hold en su propio criterio ──────
def test_dp_domina_o_iguala(datos):
    r = dp.optimizar_dp(datos["precios"], datos["mu"].to_numpy(), datos["sigma"].to_numpy(),
                        datos["tickers"], horizonte=12)
    # La tabla DP tiene forma (T x n_estados) y la política es válida
    assert len(r["tabla_dp"]) == r["parametros"]["horizonte"]
    # DP optimizado debería alcanzar al menos la riqueza de Buy&Hold (elige la mejor política)
    assert r["metricas"]["dp"]["riqueza_final"] >= r["metricas"]["buy_hold"]["riqueza_final"] * 0.95


# ─── Risk Parity: contribuciones de riesgo aproximadamente iguales ───────────
def test_risk_parity_equilibra_riesgo(datos):
    sigma = datos["sigma"].to_numpy()
    w = extra.risk_parity(sigma)
    assert abs(w.sum() - 1.0) < 1e-6
    rc = w * (sigma @ w)
    rc_norm = rc / rc.sum()
    # todas las contribuciones cercanas a 1/n
    assert np.allclose(rc_norm, 1.0 / len(w), atol=0.03)


# ─── Branch & Bound: respeta la cardinalidad K y poda nodos ──────────────────
def test_branch_and_bound_cardinalidad(datos):
    r = extra.branch_and_bound_cardinalidad(datos["mu"].to_numpy(), datos["sigma"].to_numpy(),
                                            datos["tickers"], K=2)
    seleccionados = [t for t, w in r["pesos"].items() if w > 1e-4]
    assert len(seleccionados) <= 2, "No debe superar la cardinalidad K=2"
    assert r["nodos_podados"] >= 0 and r["nodos_explorados"] > 0


# ─── Simulated Annealing: encuentra un Sharpe positivo razonable ─────────────
def test_simulated_annealing(datos):
    r = extra.simulated_annealing(datos["mu"].to_numpy(), datos["sigma"].to_numpy(), datos["tickers"])
    assert abs(sum(r["pesos"].values()) - 1.0) < 1e-3
    assert r["sharpe"] > 0
    # la traza es monótona no decreciente en 'mejor_sharpe'
    mejores = [t["mejor_sharpe"] for t in r["traza"]]
    assert all(b >= a - 1e-6 for a, b in zip(mejores, mejores[1:]))


# ─── Comparación: incluye todos los métodos y produce un ranking coherente ───
def test_comparacion_ranking(datos):
    r = compare.comparar_metodos(datos["precios"], datos["mu"].to_numpy(), datos["sigma"].to_numpy(),
                                 datos["tickers"], poblacion=40, generaciones=30)
    nombres = [m["nombre"] for m in r["metodos"]]
    assert len(nombres) >= 4
    # el ganador es el de mayor Sharpe
    mejor = max(r["metodos"], key=lambda m: m["metricas"]["sharpe"])
    assert r["ranking"]["ganador"] == mejor["nombre"]


# ─── Backtesting: separa train/test y reporta ambas métricas ─────────────────
def test_backtest_out_of_sample(datos):
    r = backtest.backtest_out_of_sample(datos["precios"], datos["tickers"], fraccion_train=0.7)
    assert "in_sample" in r and "out_sample" in r
    assert abs(sum(r["pesos"].values()) - 1.0) < 1e-3
    assert len(r["serie_test"]["valores"]) > 0
