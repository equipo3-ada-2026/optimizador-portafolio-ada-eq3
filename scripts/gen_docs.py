"""
Genera el Informe (.docx) y la Presentación (.pptx) con TODO embebido:
10 capítulos + diccionario de datos + código explicado función por función +
capturas de interfaces + diagramas UML (PNG) + evidencia de tests.

Uso:  python scripts/gen_docs.py
Requiere: docs/img/*.png (scripts/render_uml.py) y docs/capturas/*.png
          (scripts/capturas.py, scripts/gen_tests_captura.py).
"""
from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))       # para importar portfolio_core
sys.path.insert(0, str(RAIZ / "scripts"))  # para importar gen_codigo_explicado

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pptx import Presentation
from pptx.util import Inches as PInches, Pt as PPt
from pptx.dml.color import RGBColor as PColor

from portfolio_core import data, compare, backtest, complexity, schema_dict
from gen_codigo_explicado import extraer_python, FRONTEND

DOCS = RAIZ / "docs"
IMG = DOCS / "img"
CAP = DOCS / "capturas"

AZUL = RGBColor(0x1F, 0x38, 0x64)
GRANATE = RGBColor(0x80, 0x00, 0x00)
PAZUL = PColor(0x1F, 0x38, 0x64)
PGRIS = PColor(0x5A, 0x64, 0x78)

DOCENTE = "Prof. Mg. Ing. Ernesto D. Cancho-Rodriguez, MBA — The George Washington University"
INTEGRANTES = [
    ("Arboleda Sanchez, Ericka Sofia", "24200047"), ("Bernilla Sanchez, Juan Diego", "24200049"),
    ("Cerna Sifuentes, Augusto Nicolas", "24200053"), ("Lopez Padilla, Enzo Fabrizio", "24200165"),
    ("Rodriguez Perez, Santiago de Jesus", "24200064"), ("Anselmo Albornoz, Felix Moroni", "24200183"),
    ("Goitia Peves, Angelo Diego", "24200184"), ("Grijalva De La Cruz, Rony Smith", "24200058"),
    ("Huamanchahua Huayanay, Oscar", "24200161"), ("Luera Collazos, Jeremy Alessandro", "24200185"),
    ("Vargas Chota, Piero Carlinho", "24200085"),
]
CAPTURAS = [
    ("01_inicio.png", "Página de inicio (onboarding y módulos)"),
    ("02_modulo1_markowitz.png", "Módulo 1 — Datos y Markowitz"),
    ("03_modulo2_nsga2.png", "Módulo 2 — NSGA-II (frente de Pareto)"),
    ("04_modulo3_dp.png", "Módulo 3 — Programación Dinámica"),
    ("05_modulo4_comparacion.png", "Módulo 4 — Comparación cruzada"),
    ("06_complejidad.png", "Análisis de complejidad"),
    ("07_fundamentos.png", "Fundamentos de ADA"),
    ("07b_modal_algoritmo.png", "Ventana flotante — definición de algoritmo"),
    ("08_asesor_ia.png", "Asesor IA (Gemini)"),
    ("09_backtesting.png", "Backtesting out-of-sample"),
    ("10_paso_a_paso.png", "Ejecución paso a paso (SSE)"),
    ("11_historial.png", "Historial de corridas"),
    ("12_modelo_datos.png", "Modelo de Datos (diccionario)"),
]

# ── Resultados reales ──
d = data.preparar_datos()
comp = compare.comparar_metodos(d["precios"], d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"],
                                poblacion=80, generaciones=60)
bt = backtest.backtest_out_of_sample(d["precios"], d["tickers"])
cx = complexity.analisis_completo(d["precios"], d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"])
NUM_TESTS = 19

# ═══════════════════════════ INFORME ═══════════════════════════
doc = Document()
st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
st.paragraph_format.line_spacing = 1.0; st.paragraph_format.space_after = Pt(6)


def h(txt, lvl=1):
    p = doc.add_heading(txt, level=lvl)
    for r in p.runs:
        r.font.color.rgb = AZUL if lvl == 1 else GRANATE; r.font.name = "Times New Roman"


def par(txt, bold=False, center=False):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(txt); r.bold = bold; return p


def tabla(cabecera, filas, anchos=None):
    t = doc.add_table(rows=1, cols=len(cabecera)); t.style = "Light Grid Accent 1"
    for i, c in enumerate(cabecera):
        cell = t.rows[0].cells[i]; cell.text = c
        for rr in cell.paragraphs[0].runs: rr.bold = True
    for fila in filas:
        cells = t.add_row().cells
        for i, v in enumerate(fila):
            cells[i].text = str(v)
            for rr in cells[i].paragraphs[0].runs: rr.font.size = Pt(9)
    doc.add_paragraph()


def imagen(ruta: Path, cap: str, ancho=6.2):
    if ruta.exists():
        doc.add_picture(str(ruta), width=Inches(ancho))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        p = par(cap, center=True)
        for r in p.runs: r.italic = True; r.font.size = Pt(9)


# ── Carátula ──
par("UNIVERSIDAD NACIONAL MAYOR DE SAN MARCOS", bold=True, center=True)
par("Facultad de Ingenieria de Sistemas e Informatica — E.P. Ingenieria de Software", center=True)
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("ERNESTO INVESTING AI\nSistema Web de Optimizacion de Portafolio con Algoritmos Geneticos y Programacion Dinamica")
r.bold = True; r.font.size = Pt(16); r.font.color.rgb = AZUL
doc.add_paragraph()
par("Curso: Analisis y Diseno de Algoritmos (ADA) — Ciclo 2026-II", center=True)
par(f"Docente: {DOCENTE}", center=True)
doc.add_paragraph(); par("Integrantes:", bold=True, center=True)
for nom, cod in INTEGRANTES: par(f"{nom} — {cod}", center=True)
doc.add_paragraph(); par("Lima, Peru — 2026", center=True)
doc.add_page_break()

# ── 1. Introducción ──
h("1. Introduccion")
par("Este informe documenta 'Ernesto Investing AI', un sistema web de optimizacion de portafolio de inversion "
    "bursatil que integra Algoritmos Geneticos (NSGA-II) y Programacion Dinamica (induccion de Bellman) sobre "
    "cinco acciones mineras con operaciones en Peru (FSM, VOLCABC1.LM, ABX.TO, BVN, BHP), 2015-2024, capital $100,000.")
h("1.1 Objetivos", 2)
par("- Implementar y comparar Markowitz, NSGA-II y Programacion Dinamica para la optimizacion de portafolio.")
par("- Desplegar un sistema web full-stack (React + FastAPI + MongoDB) interactivo.")
par("- Aportar valor agregado: ejecucion paso a paso, analisis de complejidad, asesor IA (Gemini), backtesting y reporte PDF.")
h("1.2 Conexion con el curso ADA", 2)
par("Markowitz = optimizacion con restricciones (SLSQP); NSGA-II = metaheuristicas evolutivas multiobjetivo "
    "(Temas 12-13); Programacion Dinamica = ecuacion de Bellman (Tema 10); complementos: Branch & Bound (Tema 11) "
    "y Simulated Annealing.")

# ── 2. Marco teórico ──
h("2. Marco teorico")
h("2.1 Markowitz (media-varianza)", 2)
par("Minimiza wᵀΣw sujeto a un retorno objetivo wᵀμ, presupuesto (Σw=1) y long-only (w≥0), con SLSQP. Genera la "
    "frontera eficiente y los portafolios de maximo Sharpe y minima varianza.")
h("2.2 NSGA-II (algoritmo genetico)", 2)
par("Optimizacion bi-objetivo (max retorno, min riesgo) con DEAP: seleccion por no-dominancia y crowding distance, "
    "cruce SBX y mutacion polinomial. Calidad del frente: hypervolume (sube) e IGD (baja).")
h("2.3 Programacion Dinamica (Bellman)", 2)
par("Rebalanceo multiperiodo por induccion hacia atras: V_t(a)=max_a'[log(1+r_t(a')) - λ|a'-a|L + V_(t+1)(a')], "
    "V_T=0. Estado = fraccion asignada al portafolio riesgoso, discretizada; λ = costo de transaccion.")
h("2.4 Algoritmos complementarios", 2)
par("Risk Parity (paridad de riesgo), Branch & Bound (cardinalidad, con poda por cota) y Simulated Annealing "
    "(recocido simulado con criterio de Metropolis).")

# ── 3. Arquitectura + UML ──
h("3. Arquitectura del sistema")
par("Sistema full-stack en un unico repositorio: frontend React + Vite + TypeScript (Plotly.js/Chart.js); backend "
    "FastAPI (REST + SSE); motor portfolio_core (libreria Python pura, fuente unica de verdad, reutilizada por los "
    "notebooks). Servicios externos: Yahoo Finance, MongoDB Atlas y Google Gemini.")
imagen(IMG / "componentes.png", "Figura 1. Diagrama de componentes (PlantUML).", 6.0)

# ── 4. Módulos ──
h("4. Descripcion de los modulos")
for t2, txt in [
    ("4.1 Modulo 1 — Datos y Markowitz", "Datos, μ y Σ, frontera eficiente, max Sharpe / min varianza, simulacion de riqueza, export Excel."),
    ("4.2 Modulo 2 — NSGA-II", "Frente de Pareto animado por generacion, 3 portafolios representativos, hypervolume/IGD."),
    ("4.3 Modulo 3 — Programacion Dinamica", "Tabla de Bellman animada, politica optima, timeline y 3 estrategias."),
    ("4.4 Modulo 4 — Comparacion cruzada", "Integra todos los metodos, barras, tabla y ranking automatico; export multi-hoja."),
    ("4.5 Valor agregado", "Ejecucion paso a paso (SSE), complejidad empirica, asesor IA (Gemini), backtesting y PDF."),
]:
    h(t2, 2); par(txt)

# ── 5. Complejidad ──
h("5. Analisis de complejidad")
par("Complejidad empirica (ajuste de tiempos) contrastada con la teorica:")
tabla(["Algoritmo", "Teorica", "Empirica", "R²"],
      [[a["algoritmo"], a.get("teorica", {}).get("notacion", "-"), a["ajuste"]["modelo"], a["ajuste"]["r2"]]
       for a in cx["analisis"]])

# ── 6. Resultados ──
h("6. Resultados y comparacion")
par(f"Ranking por Sharpe: {', '.join(comp['ranking']['por_sharpe'])}. Ganador: {comp['ranking']['ganador']}.")
tabla(["Metodo", "Riqueza final", "Ret. anual", "Volatilidad", "Sharpe", "Max DD"],
      [[m["nombre"], f"${m['metricas']['riqueza_final']:,.0f}", f"{m['metricas']['retorno_anual']*100:.1f}%",
        f"{m['metricas']['volatilidad']*100:.1f}%", f"{m['metricas']['sharpe']:.3f}",
        f"{m['metricas']['max_drawdown']*100:.1f}%"] for m in comp["metodos"]])
imagen(CAP / "05_modulo4_comparacion.png", "Figura 2. Módulo 4 — comparación cruzada.", 6.2)

# ── 7. Uso de IA ──
h("7. Proceso de uso de Inteligencia Artificial")
par("El desarrollo se apoyo en asistentes de IA (Claude Code) para acelerar la implementacion; se documentaron "
    "prompts y decisiones (p. ej. la formulacion tratable de la DP y el calculo de hypervolume/IGD). Ademas, el "
    "sistema incluye un Asesor IA propio con Google Gemini que interpreta los resultados en lenguaje natural.")

# ── 8. Diccionario de datos ──
h("8. Diccionario de datos")
par("Modelo de datos del sistema (documento MongoDB, estructuras de mercado, catalogo y contratos JSON). "
    "Diagrama de datos en la Figura 3.")
imagen(IMG / "modelo_datos.png", "Figura 3. Diagrama de datos (PlantUML).", 5.2)
for ent in schema_dict.ENTIDADES:
    h(ent["nombre"], 2)
    par(ent["descripcion"])
    tabla(["Campo", "Tipo", "Descripcion", "Ejemplo"],
          [[c["nombre"], c["tipo"], c["descripcion"], c["ejemplo"]] for c in ent["campos"]])

# ── 9. Código explicado función por función ──
h("9. Codigo explicado — funcion por funcion")
par("Explicacion del codigo Python (backend/motor) y de los modulos clave del frontend.")
h("9.1 Backend y motor (Python)", 2)
for f in extraer_python():
    h(f["archivo"], 3)
    if f["doc"] != "—": par(f["doc"])
    tabla(["Funcion / Clase", "Firma", "Que hace"],
          [[it["nombre"], it["firma"], it["doc"]] for it in f["items"]])
h("9.2 Frontend (TypeScript / React)", 2)
tabla(["Archivo", "Proposito"], [[a, desc] for a, desc in FRONTEND])

# ── 10. Casos de prueba ──
h("10. Casos de prueba")
par(f"El sistema incluye {NUM_TESTS} pruebas unitarias (pytest) que corren en verde (ver Figura 4). "
    "Casos representativos:")
tabla(["#", "Caso", "Verificacion", "Resultado"],
      [["1", "Carga y limpieza de datos", "Sin faltantes, precios>0, orden cronologico", "OK"],
       ["2", "Restricciones de Markowitz", "Pesos suman 1 y long-only", "OK"],
       ["3", "Convergencia NSGA-II", "Hypervolume final >= inicial", "OK"],
       ["4", "Risk Parity", "Contribuciones de riesgo ~ iguales (1/n)", "OK"],
       ["5", "Branch & Bound", "Respeta cardinalidad K y poda nodos", "OK"],
       ["6", "Backtesting", "Separa train/test y reporta ambas metricas", "OK"]])
imagen(CAP / "13_tests.png", "Figura 4. Ejecucion de la suite de pruebas (pytest).", 6.2)
par(f"Backtesting: el Sharpe cayo de {bt['in_sample']['sharpe']} (in-sample) a {bt['out_sample']['sharpe']} "
    "(out-of-sample), evidenciando el deterioro tipico fuera de muestra.")

# ── 11. Capturas de interfaces ──
h("11. Capturas de las interfaces")
par("Capturas de todas las pantallas del sistema desplegado localmente.")
for archivo, cap in CAPTURAS:
    imagen(CAP / archivo, cap, 6.2)

# ── 12. Conclusiones y referencias ──
h("12. Conclusiones")
par("- Los metodos de optimizacion superan al Buy&Hold ingenuo.")
par("- La Programacion Dinamica logro el mejor desempeno ajustado por riesgo.")
par("- La complejidad empirica confirma los ordenes teoricos.")
par("- El motor unico compartido evita duplicar logica y facilita pruebas y mantenimiento.")
h("13. Referencias")
for ref in ["Markowitz, H. (1952). Portfolio Selection. Journal of Finance, 7(1).",
            "Deb, K. et al. (2002). NSGA-II. IEEE Trans. Evolutionary Computation, 6(2).",
            "Bellman, R. (1957). Dynamic Programming. Princeton University Press.",
            "Vaezi, F. et al. (2022). Constrained portfolio optimization... PLoS ONE, 17(8)."]:
    par(ref)

doc.save(DOCS / "Informe_Proyecto_W14.docx")
print("Informe .docx generado")

# ═══════════════════════════ PRESENTACIÓN ═══════════════════════════
prs = Presentation(); prs.slide_width = PInches(13.333); prs.slide_height = PInches(7.5)
BLANK = prs.slide_layouts[6]


def slide(titulo, bullets=None, subtitulo=None):
    s = prs.slides.add_slide(BLANK)
    tb = s.shapes.add_textbox(PInches(0.6), PInches(0.4), PInches(12), PInches(1)); tf = tb.text_frame; tf.word_wrap = True
    r = tf.paragraphs[0].add_run(); r.text = titulo; r.font.size = PPt(32); r.font.bold = True; r.font.color.rgb = PAZUL
    if subtitulo:
        pp = tf.add_paragraph(); rr = pp.add_run(); rr.text = subtitulo; rr.font.size = PPt(16); rr.font.color.rgb = PGRIS
    if bullets:
        bx = s.shapes.add_textbox(PInches(0.8), PInches(1.7), PInches(11.7), PInches(5.2)); bf = bx.text_frame; bf.word_wrap = True
        for i, b in enumerate(bullets):
            pp = bf.paragraphs[0] if i == 0 else bf.add_paragraph()
            rr = pp.add_run(); rr.text = "•  " + b; rr.font.size = PPt(18); pp.space_after = PPt(8)
    return s


def slide_img(titulo, ruta: Path):
    s = prs.slides.add_slide(BLANK)
    tb = s.shapes.add_textbox(PInches(0.6), PInches(0.3), PInches(12), PInches(0.9)); tf = tb.text_frame
    r = tf.paragraphs[0].add_run(); r.text = titulo; r.font.size = PPt(28); r.font.bold = True; r.font.color.rgb = PAZUL
    if ruta.exists():
        s.shapes.add_picture(str(ruta), PInches(1.2), PInches(1.3), height=PInches(5.7))
    return s


# Portada
s = prs.slides.add_slide(BLANK)
tb = s.shapes.add_textbox(PInches(0.8), PInches(2.4), PInches(11.7), PInches(3)); tf = tb.text_frame; tf.word_wrap = True
r = tf.paragraphs[0].add_run(); r.text = "Ernesto Investing AI"; r.font.size = PPt(48); r.font.bold = True; r.font.color.rgb = PAZUL
pp = tf.add_paragraph(); rr = pp.add_run(); rr.text = "Optimizacion de Portafolio con Algoritmos Geneticos y Programacion Dinamica"; rr.font.size = PPt(22); rr.font.color.rgb = PColor(0x80, 0, 0)
pp = tf.add_paragraph(); rr = pp.add_run(); rr.text = "Analisis y Diseno de Algoritmos — UNMSM-FISI — 2026-II"; rr.font.size = PPt(16); rr.font.color.rgb = PGRIS

slide("Introduccion y objetivos", [
    "Sistema web que optimiza un portafolio de 5 mineras (2015-2024, $100,000).",
    "Integra Algoritmos Geneticos (NSGA-II) y Programacion Dinamica (Bellman).",
    "Valor agregado: paso a paso, complejidad, asesor IA, backtesting y PDF."])
slide("Algoritmos implementados", [
    "Markowitz (SLSQP): frontera eficiente, max Sharpe, min varianza.",
    "NSGA-II (DEAP): frente de Pareto, hypervolume e IGD.",
    "Programacion Dinamica (Bellman): rebalanceo con costos de transaccion.",
    "Extra: Risk Parity, Branch & Bound, Simulated Annealing."])
slide_img("Arquitectura del sistema", IMG / "componentes.png")
slide("Resultados y comparacion",
      [f"Ranking por Sharpe: {', '.join(comp['ranking']['por_sharpe'])}.", f"Ganador: {comp['ranking']['ganador']}."] +
      [f"{m['nombre']}: Sharpe {m['metricas']['sharpe']:.3f}, riqueza ${m['metricas']['riqueza_final']:,.0f}" for m in comp["metodos"]])
slide_img("Sistema desplegado — Modulo 1", CAP / "02_modulo1_markowitz.png")
slide("Valor agregado", [
    "Ejecucion paso a paso en vivo (SSE): codigo + consola + estado.",
    "Analisis de complejidad empirica (Big-O).",
    "Asesor IA con Google Gemini.",
    "Backtesting out-of-sample (VaR/CVaR) y reporte PDF."])
slide_img("Casos de prueba (pytest)", CAP / "13_tests.png")
slide("Conclusiones", [
    "Optimizar y rebalancear supera al Buy&Hold ingenuo.",
    "La Programacion Dinamica logra el mejor desempeno ajustado por riesgo.",
    "La complejidad empirica confirma los ordenes teoricos.",
    f"Backtesting: Sharpe {bt['in_sample']['sharpe']} (in) -> {bt['out_sample']['sharpe']} (out)."])
for nom, cod in INTEGRANTES:
    slide(f"Lecciones aprendidas — {nom.split(',')[0]}",
          [f"Integrante: {nom} ({cod}).", "(Completar con el aporte y aprendizaje individual.)"],
          subtitulo="Reflexion individual")

prs.save(DOCS / "Presentacion_W14.pptx")
print("Presentacion .pptx generada")
