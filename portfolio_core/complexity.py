"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.complexity — Análisis de complejidad empírica
═══════════════════════════════════════════════════════════════════════════════

Mide el tiempo de ejecución de cada algoritmo en función del tamaño del problema
y ajusta el orden de complejidad empírico (potencia O(nᵖ) o exponencial O(2ⁿ)),
comparando el ajuste log-log frente al semi-log. Es el enfoque característico de
un curso de ANÁLISIS de algoritmos.
"""
from __future__ import annotations

import time

import numpy as np

from . import dp as dp_mod
from . import extra as extra_mod
from . import markowitz as mk
from . import nsga2 as ga


def _medir(fn) -> float:
    t = time.perf_counter()
    fn()
    return time.perf_counter() - t


def _sigma_sintetica(n: int, semilla: int = 3):
    """Matriz de covarianza SPD y vector de retornos sintéticos de tamaño n."""
    rng = np.random.default_rng(semilla + n)
    A = rng.standard_normal((n, n))
    sigma = (A @ A.T) / n * 0.1 + np.eye(n) * 0.04
    mu = rng.random(n) * 0.2 - 0.03
    return mu, sigma


def _nucleo_bellman(S: int, T: int = 24) -> None:
    """Núcleo aislado de la inducción hacia atrás de Bellman con S estados y T periodos."""
    rng = np.random.default_rng(11 + S)
    seg_ret = rng.standard_normal((T, S)) * 0.05
    grid = np.linspace(0.0, 1.0, S)
    costo = 0.001 * np.abs(grid[None, :] - grid[:, None]) * 1.0
    V = np.zeros((T + 1, S))
    for t in range(T - 1, -1, -1):
        total = np.log1p(seg_ret[t])[None, :] - costo + V[t + 1][None, :]
        V[t] = total.max(axis=1)
        _ = total.argmax(axis=1)


def _ajustar_complejidad(x, y, permitir_exp: bool = True) -> dict:
    """
    Ajusta potencia (log-log) y —si 'permitir_exp'— exponencial (semi-log), y
    devuelve el mejor. El modelo exponencial solo se considera cuando tiene sentido
    (p. ej. Branch & Bound vs. nº de activos); los algoritmos polinómicos lo excluyen.
    """
    x = np.asarray(x, dtype=float)
    y = np.maximum(np.asarray(y, dtype=float), 1e-6)
    lx, ly = np.log(x), np.log(y)

    p, la = np.polyfit(lx, ly, 1)
    r2_pot = 1 - ((ly - (la + p * lx)) ** 2).sum() / (((ly - ly.mean()) ** 2).sum() + 1e-12)

    b, la2 = np.polyfit(x, ly, 1)
    r2_exp = 1 - ((ly - (la2 + b * x)) ** 2).sum() / (((ly - ly.mean()) ** 2).sum() + 1e-12)

    if permitir_exp and r2_exp > r2_pot + 0.05 and b > 0:
        return {"modelo": "O(2ⁿ) — exponencial", "exponente": None, "r2": round(float(r2_exp), 3),
                "curva": [round(float(np.exp(la2 + b * xi)), 6) for xi in x]}

    if p < 0.35:
        etiqueta = "O(1) — constante"
    elif p < 1.4:
        etiqueta = "O(n) — lineal"
    elif p < 2.4:
        etiqueta = "O(n²) — cuadrática"
    else:
        etiqueta = f"O(n^{p:.1f})"
    return {"modelo": etiqueta, "exponente": round(float(p), 2), "r2": round(float(r2_pot), 3),
            "curva": [round(float(np.exp(la + p * xi)), 6) for xi in lx]}


# ─────────────────────────────────────────────────────────────────────────────
def analisis_completo(precios, mu, sigma, tickers) -> dict:
    mu = np.asarray(mu, dtype=float)
    sigma = np.asarray(sigma, dtype=float)
    resultados = []

    # 1) Markowitz — vs. nº de puntos de la frontera (esperado O(n))
    sizes = [20, 40, 60, 90, 130, 180]
    times = [_medir(lambda n=n: mk.frontera_eficiente(mu, sigma, n)) for n in sizes]
    resultados.append({"algoritmo": "Markowitz (frontera)", "variable": "nº de puntos",
                       "sizes": sizes, "times": [round(t, 5) for t in times],
                       "ajuste": _ajustar_complejidad(sizes, times, permitir_exp=False),
                       "teorica": {"notacion": "O(n)",
                                   "justificacion": "n puntos de la frontera; cada punto resuelve una "
                                   "optimización SLSQP de costo (aprox.) constante en el nº de activos. Lineal en n."}})

    # 2) NSGA-II — vs. nº de generaciones (esperado O(n))
    sizes = [10, 20, 30, 50, 70, 100]
    times = [_medir(lambda g=g: ga.optimizar_nsga2(mu, sigma, tickers, poblacion=40, generaciones=g)) for g in sizes]
    resultados.append({"algoritmo": "NSGA-II (genético)", "variable": "nº de generaciones",
                       "sizes": sizes, "times": [round(t, 5) for t in times],
                       "ajuste": _ajustar_complejidad(sizes, times, permitir_exp=False),
                       "teorica": {"notacion": "O(NGEN · M · MU²)",
                                   "justificacion": "Por generación, el ordenamiento no dominado de NSGA-II cuesta "
                                   "O(M·MU²) (M objetivos, MU individuos). Con MU fijo, es lineal en NGEN."}})

    # 3) DP — núcleo de la recurrencia de Bellman vs. nº de estados (esperado O(S²):
    #    doble bucle estado×estado por periodo). Se aísla del cálculo de anclas (SLSQP),
    #    que es constante y dominaría el tiempo en tamaños pequeños.
    sizes = [40, 80, 160, 320, 480, 640]
    times = [_medir(lambda S=S: _nucleo_bellman(S, T=40)) for S in sizes]
    resultados.append({"algoritmo": "Prog. Dinámica (recurrencia Bellman)", "variable": "nº de estados",
                       "sizes": sizes, "times": [round(t, 5) for t in times],
                       "ajuste": _ajustar_complejidad(sizes, times, permitir_exp=False),
                       "teorica": {"notacion": "O(T · S²)",
                                   "justificacion": "La recurrencia V_t(a)=max_a'[…] evalúa, para cada uno de los S "
                                   "estados y T periodos, una transición sobre los S estados destino: T·S·S."}})

    # 4) Branch & Bound — vs. nº de activos (peor caso exponencial)
    sizes = [3, 4, 5, 6, 7, 8, 9, 10]
    times = []
    for n in sizes:
        m2, s2 = _sigma_sintetica(n)
        tk = [f"A{i}" for i in range(n)]
        times.append(_medir(lambda m2=m2, s2=s2, tk=tk: extra_mod.branch_and_bound_cardinalidad(m2, s2, tk, K=3)))
    resultados.append({"algoritmo": "Branch & Bound", "variable": "nº de activos",
                       "sizes": sizes, "times": [round(t, 5) for t in times],
                       "ajuste": _ajustar_complejidad(sizes, times, permitir_exp=True),
                       "teorica": {"notacion": "O(2ⁿ) peor caso · O(nᴷ) acotado",
                                   "justificacion": "El árbol de inclusión/exclusión tiene 2ⁿ hojas en el peor "
                                   "caso; la poda por cota y la restricción de cardinalidad K lo reducen a ~O(nᴷ)."}})

    return {"analisis": resultados}
