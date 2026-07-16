"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.nsga2 — Algoritmo Genético multiobjetivo NSGA-II (DEAP)
═══════════════════════════════════════════════════════════════════════════════

Optimización BI-OBJETIVO del portafolio: maximizar retorno esperado y minimizar
riesgo (volatilidad). Produce el frente de Pareto, 3 portafolios representativos
(conservador, agresivo, máximo Sharpe) y métricas de calidad del frente
(hypervolume e IGD) por generación, además de snapshots para animar la evolución.

Representación : vector de pesos reales en [0,1], normalizado a Σw=1 al evaluar.
Selección      : NSGA-II (ordenamiento no dominado + crowding distance).
Cruce          : SBX acotado (cxSimulatedBinaryBounded).
Mutación       : polinomial acotada (mutPolynomialBounded).

Ref.: Deb, Pratap, Agarwal & Meyarivan (2002), "A fast and elitist multiobjective
genetic algorithm: NSGA-II", IEEE Trans. Evolutionary Computation 6(2).
"""
from __future__ import annotations

import random

import numpy as np
from deap import base, creator, tools

from .config import TASA_LIBRE_RIESGO

# ─── Definición de tipos DEAP (una sola vez a nivel de módulo) ───────────────
# Maximizar objetivo 1 (retorno), minimizar objetivo 2 (riesgo).
if not hasattr(creator, "FitnessPareto"):
    creator.create("FitnessPareto", base.Fitness, weights=(1.0, -1.0))
if not hasattr(creator, "IndividuoPareto"):
    creator.create("IndividuoPareto", list, fitness=creator.FitnessPareto)


def _normalizar(ind) -> np.ndarray:
    """Convierte los genes a pesos válidos (no negativos, suma 1)."""
    w = np.clip(np.asarray(ind, dtype=float), 0.0, None)
    s = w.sum()
    return w / s if s > 0 else np.repeat(1.0 / len(w), len(w))


def _objetivos(ind, mu, sigma):
    """(retorno esperado, volatilidad) del individuo."""
    w = _normalizar(ind)
    ret = float(np.dot(w, mu))
    vol = float(np.sqrt(w @ sigma @ w))
    return ret, vol


def _hipervolumen_2d(puntos_vol_negret: list[tuple[float, float]],
                     ref: tuple[float, float]) -> float:
    """
    Hypervolume 2D (minimización en ambos ejes: x=volatilidad, y=−retorno).
    'ref' es el punto nadir (peor). Mide el área dominada por el frente.
    """
    # frente no dominado, ordenado por x ascendente (=> y descendente)
    pts = sorted(set(puntos_vol_negret))
    frente: list[tuple[float, float]] = []
    mejor_y = float("inf")
    for x, y in pts:
        if y < mejor_y:
            frente.append((x, y))
            mejor_y = y
    if not frente:
        return 0.0
    r_x, r_y = ref
    hv = 0.0
    for i, (x, y) in enumerate(frente):
        x_next = frente[i + 1][0] if i + 1 < len(frente) else r_x
        if x_next > x and r_y > y:
            hv += (x_next - x) * (r_y - y)
    return round(hv, 6)


def _igd(frente_obtenido: list[tuple[float, float]],
         frente_ref: list[tuple[float, float]]) -> float:
    """Inverted Generational Distance: distancia media de la referencia al frente obtenido."""
    if not frente_obtenido or not frente_ref:
        return 0.0
    obt = np.array(frente_obtenido)
    total = 0.0
    for p in frente_ref:
        d = np.sqrt(((obt - np.array(p)) ** 2).sum(axis=1))
        total += d.min()
    return round(total / len(frente_ref), 6)


def _frente_no_dominado(poblacion, mu, sigma):
    """Devuelve la lista de individuos del primer frente de Pareto."""
    return tools.sortNondominated(poblacion, len(poblacion), first_front_only=True)[0]


def optimizar_nsga2(mu, sigma, tickers, poblacion: int = 100, generaciones: int = 80,
                    prob_cruce: float = 0.9, prob_mutacion: float = 0.2,
                    semilla: int = 42, frente_referencia: list[tuple[float, float]] | None = None,
                    max_frames: int = 40, rf: float = TASA_LIBRE_RIESGO) -> dict:
    """
    Ejecuta NSGA-II y devuelve un dict serializable con el frente final, los 3
    portafolios representativos, la convergencia (hypervolume/IGD) y los snapshots
    de animación (frente por generación).
    """
    random.seed(semilla)
    np.random.seed(semilla)
    mu = np.asarray(mu, dtype=float)
    sigma = np.asarray(sigma, dtype=float)
    n = len(mu)

    # población múltiplo de 4 (requisito de selTournamentDCD)
    poblacion = max(8, poblacion - poblacion % 4)

    toolbox = base.Toolbox()
    toolbox.register("attr", random.random)
    toolbox.register("individuo", tools.initRepeat, creator.IndividuoPareto, toolbox.attr, n)
    toolbox.register("poblacion", tools.initRepeat, list, toolbox.individuo)
    toolbox.register("evaluar", lambda ind: _objetivos(ind, mu, sigma))
    toolbox.register("cruzar", tools.cxSimulatedBinaryBounded, low=0.0, up=1.0, eta=15.0)
    toolbox.register("mutar", tools.mutPolynomialBounded, low=0.0, up=1.0, eta=20.0, indpb=1.0 / n)
    toolbox.register("seleccionar", tools.selNSGA2)

    # punto de referencia para el hypervolume (nadir)
    vol_ind = np.sqrt(np.diag(sigma))
    ref = (float(vol_ind.max()) * 1.3, float(-(mu.min() - 0.05)))

    # población inicial
    pop = toolbox.poblacion(n=poblacion)
    for ind in pop:
        ind.fitness.values = toolbox.evaluar(ind)
    pop = toolbox.seleccionar(pop, poblacion)

    cada = max(1, generaciones // max_frames)
    gens_conv, hv_hist, igd_hist = [], [], []
    snapshots = []

    def _registrar(gen):
        frente = _frente_no_dominado(pop, mu, sigma)
        vr = [ind.fitness.values for ind in frente]  # (ret, vol)
        puntos = [{"retorno": round(r, 6), "volatilidad": round(v, 6)} for r, v in vr]
        hv = _hipervolumen_2d([(v, -r) for r, v in vr], ref)
        ref_front = frente_referencia or [(v, r) for r, v in vr]
        igd = _igd([(v, r) for r, v in vr], ref_front)
        gens_conv.append(gen); hv_hist.append(hv); igd_hist.append(igd)
        snapshots.append({"generacion": gen, "puntos": puntos, "hypervolume": hv, "igd": igd})

    _registrar(0)

    # ─── Bucle evolutivo ───
    for gen in range(1, generaciones + 1):
        descendencia = tools.selTournamentDCD(pop, poblacion)
        descendencia = [toolbox.clone(ind) for ind in descendencia]
        for c1, c2 in zip(descendencia[::2], descendencia[1::2]):
            if random.random() <= prob_cruce:
                toolbox.cruzar(c1, c2)
            if random.random() <= prob_mutacion:
                toolbox.mutar(c1)
            if random.random() <= prob_mutacion:
                toolbox.mutar(c2)
            del c1.fitness.values, c2.fitness.values
        invalidos = [ind for ind in descendencia if not ind.fitness.valid]
        for ind in invalidos:
            ind.fitness.values = toolbox.evaluar(ind)
        pop = toolbox.seleccionar(pop + descendencia, poblacion)
        if gen % cada == 0 or gen == generaciones:
            _registrar(gen)

    # ─── Frente final y portafolios representativos ───
    frente = _frente_no_dominado(pop, mu, sigma)
    detalle = []
    for ind in frente:
        w = _normalizar(ind)
        ret, vol = ind.fitness.values
        sharpe = (ret - rf) / vol if vol > 0 else 0.0
        detalle.append({
            "pesos": {t: round(float(wi), 6) for t, wi in zip(tickers, w)},
            "retorno": round(ret, 6), "volatilidad": round(vol, 6), "sharpe": round(sharpe, 6),
        })
    detalle.sort(key=lambda d: d["volatilidad"])

    representativos = {
        "conservador": min(detalle, key=lambda d: d["volatilidad"]),
        "agresivo": max(detalle, key=lambda d: d["retorno"]),
        "max_sharpe": max(detalle, key=lambda d: d["sharpe"]),
    }

    return {
        "tickers": list(tickers),
        "frente": detalle,
        "representativos": representativos,
        "convergencia": {"generaciones": gens_conv, "hypervolume": hv_hist, "igd": igd_hist},
        "snapshots": snapshots,
        "parametros": {
            "poblacion": poblacion, "generaciones": generaciones,
            "prob_cruce": prob_cruce, "prob_mutacion": prob_mutacion,
        },
    }
