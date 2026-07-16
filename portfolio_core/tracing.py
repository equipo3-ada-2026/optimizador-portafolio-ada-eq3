"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.tracing — Ejecución paso a paso de los algoritmos
═══════════════════════════════════════════════════════════════════════════════

Genera una secuencia de "pasos" que describen la ejecución de cada algoritmo:
qué línea de código se está ejecutando, un mensaje de consola y el estado/salida
en ese punto. El backend los transmite por SSE para visualizar la ejecución en
vivo (código resaltado + consola + gráfico del estado).

Cada paso es un dict:
  {"tipo": "paso", "paso": int, "fase": str, "linea": int|list[int],
   "consola": str, "estado": dict|None}
"""
from __future__ import annotations

import numpy as np

from . import dp as dp_mod
from . import extra as extra_mod
from . import markowitz as mk
from . import nsga2 as ga
from .config import TASA_LIBRE_RIESGO
from .metrics import retorno_esperado, volatilidad

# ─── Listados de código mostrados en la UI (una línea por elemento) ──────────
CODIGO = {
    "markowitz": [
        "def frontera_eficiente(mu, Σ, n):",
        "    w_mv = min  wᵀΣw   s.a. Σw=1, w≥0     # mínima varianza",
        "    objetivos = linspace(ret_min, ret_max, n)",
        "    for r* in objetivos:                   # barrer retornos objetivo",
        "        w = min wᵀΣw  s.a. wᵀμ=r*, Σw=1, w≥0   # SLSQP",
        "        registrar(σ=√(wᵀΣw), μ=wᵀμ)",
        "    return frontera",
    ],
    "nsga2": [
        "pop = inicializar(MU)                       # población aleatoria",
        "evaluar(pop)                                # objetivos (retorno, riesgo)",
        "pop = seleccionar_NSGA2(pop)                # ranking + crowding",
        "for gen in range(NGEN):",
        "    hijos = torneo_DCD(pop)                 # selección binaria",
        "    cruce_SBX(hijos, p_cx)                  # recombinación",
        "    mutacion_polinomial(hijos, p_mut)",
        "    evaluar(hijos)",
        "    pop = seleccionar_NSGA2(pop + hijos)    # elitismo",
        "    registrar(frente, hypervolume, IGD)",
    ],
    "dp": [
        "w_seg, w_rie = min_varianza(), max_sharpe()   # anclas",
        "grilla a ∈ {0, paso, …, 1};  V[T] = 0          # cond. terminal",
        "for t in range(T-1, -1, -1):                  # inducción hacia atrás",
        "    for a in grilla:                          # estado actual",
        "        V[t][a] = max_a' [ log(1+r_t(a'))",
        "                  − λ·|a'−a|·L + V[t+1][a'] ]  # Bellman",
        "        política[t][a] = argmax_a'",
        "return V, política                            # simular estrategias",
    ],
    "branch_and_bound": [
        "mejor = −∞;  cola = [raíz]                    # selección con cardinalidad K",
        "while cola:",
        "    nodo = cola.pop()                         # explorar",
        "    if cota_superior(nodo) ≤ mejor:  podar    # bound",
        "    if completo(nodo):  mejor = max(mejor, valor(nodo))",
        "    else:  cola += ramificar(nodo)            # branch (incluir/excluir activo)",
        "return mejor",
    ],
    "simulated_annealing": [
        "s = solución_inicial();  T = T0",
        "while T > T_min:",
        "    s' = vecino(s)                            # perturbación",
        "    Δ = costo(s') − costo(s)",
        "    if Δ < 0 or random() < exp(−Δ/T):  s = s' # aceptar (Metropolis)",
        "    T = α · T                                 # enfriamiento",
        "return mejor_s",
    ],
}


def _rf():
    return TASA_LIBRE_RIESGO


# ─────────────────────────────────────────────────────────────────────────────
#  Markowitz — barrido de la frontera eficiente
# ─────────────────────────────────────────────────────────────────────────────
def pasos_markowitz(mu, sigma, tickers, n: int = 40):
    mu = np.asarray(mu, float); sigma = np.asarray(sigma, float)
    paso = 0

    def emitir(linea, consola, estado=None, fase=""):
        nonlocal paso; paso += 1
        return {"tipo": "paso", "paso": paso, "fase": fase, "linea": linea,
                "consola": consola, "estado": estado}

    w_mv = mk.minima_varianza(mu, sigma)
    ret_min = retorno_esperado(w_mv, mu)
    yield emitir(1, f"Portafolio de mínima varianza: σ={volatilidad(w_mv, sigma):.4f}, μ={ret_min:.4f}", fase="Inicio")
    ret_max = float(mu.max())
    objetivos = np.linspace(ret_min, ret_max, n)
    yield emitir(2, f"Barriendo {n} retornos objetivo en [{ret_min:.3f}, {ret_max:.3f}]", fase="Barrido")

    vols, rets = [], []
    for i, r in enumerate(objetivos):
        w = mk._min_var_para_retorno(mu, sigma, r)
        v = round(float(volatilidad(w, sigma)), 5); rr = round(float(retorno_esperado(w, mu)), 5)
        vols.append(v); rets.append(rr)
        yield emitir([4, 5], f"[{i + 1}/{n}] r*={r:.3f}  →  σ={v:.4f}  (Sharpe={(rr - _rf()) / v:.3f})",
                     estado={"tipo": "frontera", "volatilidades": vols[:], "retornos": rets[:]}, fase="SLSQP")
    yield emitir(6, "Frontera eficiente completa.", fase="Fin")


# ─────────────────────────────────────────────────────────────────────────────
#  NSGA-II — evolución generación a generación (reutiliza el motor)
# ─────────────────────────────────────────────────────────────────────────────
def pasos_nsga2(mu, sigma, tickers, poblacion=80, generaciones=60,
                prob_cruce=0.9, prob_mutacion=0.2, frente_referencia=None):
    res = ga.optimizar_nsga2(mu, sigma, tickers, poblacion=poblacion, generaciones=generaciones,
                             prob_cruce=prob_cruce, prob_mutacion=prob_mutacion,
                             frente_referencia=frente_referencia)
    paso = 0

    def emitir(linea, consola, estado=None, fase=""):
        nonlocal paso; paso += 1
        return {"tipo": "paso", "paso": paso, "fase": fase, "linea": linea,
                "consola": consola, "estado": estado}

    yield emitir(0, f"Inicializando población (MU={res['parametros']['poblacion']}).", fase="Init")
    yield emitir(1, "Evaluando objetivos (retorno, riesgo) de cada individuo.", fase="Init")
    yield emitir(2, "Selección NSGA-II: ranking no dominado + crowding distance.", fase="Init")

    for snap in res["snapshots"]:
        g = snap["generacion"]
        if g == 0:
            continue
        yield emitir(4, f"Gen {g}: selección por torneo binario (DCD).", fase=f"Gen {g}")
        yield emitir([5, 6], f"Gen {g}: cruce SBX (p={prob_cruce}) y mutación polinomial (p={prob_mutacion}).", fase=f"Gen {g}")
        yield emitir([7, 8], f"Gen {g}: evaluación de hijos y selección elitista (pop+hijos).", fase=f"Gen {g}")
        yield emitir(9, f"Gen {g}:  HV={snap['hypervolume']:.4f}   IGD={snap['igd']:.4f}   |frente|={len(snap['puntos'])}",
                     estado={"tipo": "pareto", "puntos": snap["puntos"],
                             "hypervolume": snap["hypervolume"], "igd": snap["igd"], "generacion": g},
                     fase=f"Gen {g}")
    mejor = res["representativos"]["max_sharpe"]
    yield emitir(9, f"Frente final: {len(res['frente'])} soluciones. Máx. Sharpe={mejor['sharpe']:.3f}.", fase="Fin")


# ─────────────────────────────────────────────────────────────────────────────
#  DP — inducción hacia atrás de Bellman (reutiliza el motor)
# ─────────────────────────────────────────────────────────────────────────────
def pasos_dp(precios, mu, sigma, tickers, horizonte=12, costo_transaccion=0.001, paso_grilla=0.10):
    res = dp_mod.optimizar_dp(precios, mu, sigma, tickers, horizonte=horizonte,
                              costo_transaccion=costo_transaccion, paso_grilla=paso_grilla)
    grid = res["grid"]; tabla = res["tabla_dp"]; politica = res["politica"]
    T = len(tabla); ng = len(grid)
    paso = 0

    def emitir(linea, consola, estado=None, fase=""):
        nonlocal paso; paso += 1
        return {"tipo": "paso", "paso": paso, "fase": fase, "linea": linea,
                "consola": consola, "estado": estado}

    yield emitir(0, f"Anclas: mín. varianza (seguro) y máx. Sharpe (riesgoso). Turnover L={res['parametros']['turnover_anclas']}.", fase="Init")
    yield emitir(1, f"Grilla de {ng} estados (paso {paso_grilla}); horizonte T={T}. Condición terminal V[T]=0.", fase="Init")

    z = [[None] * ng for _ in range(T)]
    for t in range(T - 1, -1, -1):
        z[t] = tabla[t]
        mejor_i = int(np.argmax(tabla[t]))
        yield emitir([2, 3, 4, 5, 6],
                     f"Periodo {t}: V_t(a)=max_a'[log(1+r)−λ|a'−a|L+V_(t+1)].  Mejor V={tabla[t][mejor_i]:.3f} en a={grid[mejor_i]}, política→{politica[t][mejor_i]}",
                     estado={"tipo": "dp", "z": [fila[:] for fila in z], "grid": grid, "periodo": t},
                     fase=f"Periodo {t}")
    yield emitir(7, "Política óptima calculada. Simulando Buy&Hold / DP / Siempre Rebalancear.", fase="Fin")


# ─────────────────────────────────────────────────────────────────────────────
#  Branch & Bound — exploración del árbol con poda (reutiliza el motor)
# ─────────────────────────────────────────────────────────────────────────────
def pasos_branch_and_bound(mu, sigma, tickers, K: int = 3):
    res = extra_mod.branch_and_bound_cardinalidad(mu, sigma, tickers, K=K)
    paso = 0
    hist_x, hist_y = [], []
    explor = podados = 0
    mejor = -1e9

    def emitir(linea, consola, estado=None, fase=""):
        nonlocal paso; paso += 1
        return {"tipo": "paso", "paso": paso, "fase": fase, "linea": linea,
                "consola": consola, "estado": estado}

    yield emitir(0, f"Selección con cardinalidad K={K}. Objetivo: máximo Sharpe.", fase="Init")
    for ev in res["traza"]:
        e = ev["evento"]
        if e == "incluir":
            yield emitir(5, f"Rama: INCLUIR {ev['activo']} (nivel {ev['nivel']}).", fase="Branch")
        elif e == "excluir":
            yield emitir(5, f"Rama: EXCLUIR {ev['activo']} (nivel {ev['nivel']}).", fase="Branch")
        elif e == "podar":
            podados += 1
            yield emitir(3, f"✂️ PODAR: cota {ev['cota']} ≤ mejor {ev['mejor']} (incluidos {ev['incluidos']}).", fase="Bound")
        elif e == "hoja":
            explor += 1
            hist_x.append(explor); hist_y.append(max(mejor, -0.0 if mejor < -1e8 else mejor))
            yield emitir(4, f"Hoja: {ev['incluidos']} → Sharpe {ev['sharpe']}.", fase="Hoja",
                         estado={"tipo": "bb", "x": hist_x[:], "y": [round(v, 4) for v in hist_y],
                                 "explorados": explor, "podados": podados})
        elif e == "mejora":
            mejor = ev["sharpe"]
            if hist_y:
                hist_y[-1] = mejor
            yield emitir(4, f"⭐ Nuevo mejor: {ev['incluidos']} Sharpe {ev['sharpe']}.", fase="Mejora")
    yield emitir(6, f"Óptimo: {res['seleccion']} · Sharpe {res['sharpe']} · explorados {res['nodos_explorados']}, podados {res['nodos_podados']}.", fase="Fin")


# ─────────────────────────────────────────────────────────────────────────────
#  Simulated Annealing — recocido simulado (reutiliza el motor)
# ─────────────────────────────────────────────────────────────────────────────
def pasos_simulated_annealing(mu, sigma, tickers):
    res = extra_mod.simulated_annealing(mu, sigma, tickers, alpha=0.90)
    paso = 0
    xs, actual, mejor = [], [], []

    def emitir(linea, consola, estado=None, fase=""):
        nonlocal paso; paso += 1
        return {"tipo": "paso", "paso": paso, "fase": fase, "linea": linea,
                "consola": consola, "estado": estado}

    yield emitir(0, "Solución inicial aleatoria; temperatura T=T0.", fase="Init")
    for ev in res["traza"]:
        xs.append(ev["iter"]); actual.append(ev["sharpe_actual"]); mejor.append(ev["mejor_sharpe"])
        yield emitir([2, 3, 4, 5],
                     f"T={ev['temp']}: perturbación + Metropolis · iter {ev['iter']} · Sharpe actual {ev['sharpe_actual']} · mejor {ev['mejor_sharpe']} · enfriando.",
                     estado={"tipo": "sa", "x": xs[:], "actual": actual[:], "mejor": mejor[:]}, fase="Recocido")
    yield emitir(6, f"Mejor solución: Sharpe {res['sharpe']} en {res['iteraciones']} iteraciones.", fase="Fin")
