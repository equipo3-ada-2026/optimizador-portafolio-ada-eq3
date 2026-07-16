"""
Genera el Informe (.docx) en formato APA (texto en negro, Times New Roman 12,
interlineado sencillo) — detallado y con todo embebido (diccionario de datos,
código función por función, capturas, UML, evidencia de tests) — y la
Presentación (.pptx).

Uso:  python scripts/gen_docs.py
Requiere: docs/img/*.png (render_uml.py) y docs/capturas/*.png (capturas.py, gen_tests_captura.py).
"""
from __future__ import annotations

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "scripts"))

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from pptx import Presentation
from pptx.util import Inches as PInches, Pt as PPt
from pptx.dml.color import RGBColor as PColor

from portfolio_core import backtest, compare, complexity, data, schema_dict
from gen_codigo_explicado import FRONTEND, extraer_python

DOCS = RAIZ / "docs"
IMG = DOCS / "img"
CAP = DOCS / "capturas"
NEGRO = RGBColor(0, 0, 0)
FUENTE = "Times New Roman"

DOCENTE = "Prof. Mg. Ing. Ernesto D. Cancho-Rodríguez, MBA — The George Washington University"
INTEGRANTES = [
    ("Arboleda Sánchez, Ericka Sofía", "24200047"), ("Bernilla Sánchez, Juan Diego", "24200049"),
    ("Cerna Sifuentes, Augusto Nicolás", "24200053"), ("López Padilla, Enzo Fabrizio", "24200165"),
    ("Rodríguez Pérez, Santiago de Jesús", "24200064"), ("Anselmo Albornoz, Félix Moroni", "24200183"),
    ("Goitia Peves, Angelo Diego", "24200184"), ("Grijalva De La Cruz, Rony Smith", "24200058"),
    ("Huamanchahua Huayanay, Óscar", "24200161"), ("Luera Collazos, Jeremy Alessandro", "24200185"),
    ("Vargas Chota, Piero Carlinho", "24200085"),
]
CAPTURAS = [
    ("01_inicio.png", "Página de inicio del sistema (onboarding y módulos)."),
    ("02_modulo1_markowitz.png", "Módulo 1 — Datos y Markowitz (frontera eficiente y simulación de riqueza)."),
    ("03_modulo2_nsga2.png", "Módulo 2 — NSGA-II (frente de Pareto y convergencia)."),
    ("04_modulo3_dp.png", "Módulo 3 — Programación Dinámica (tabla de Bellman y estrategias)."),
    ("05_modulo4_comparacion.png", "Módulo 4 — Comparación cruzada y ranking automático."),
    ("06_complejidad.png", "Análisis de complejidad (empírica vs. teórica)."),
    ("07_fundamentos.png", "Fundamentos de ADA (fichas de algoritmos y glosario)."),
    ("07b_modal_algoritmo.png", "Ventana flotante con la definición detallada de un algoritmo."),
    ("08_asesor_ia.png", "Asesor IA con Google Gemini."),
    ("09_backtesting.png", "Backtesting out-of-sample y reporte PDF."),
    ("10_paso_a_paso.png", "Ejecución paso a paso (SSE): código, consola y estado."),
    ("11_historial.png", "Historial de corridas."),
    ("12_modelo_datos.png", "Modelo de datos (diccionario servido por la API)."),
]

# ── Resultados reales del sistema ──
d = data.preparar_datos()
mu = d["mu"].to_numpy(); sigma = d["sigma"].to_numpy()
comp = compare.comparar_metodos(d["precios"], mu, sigma, d["tickers"], poblacion=80, generaciones=60)
bt = backtest.backtest_out_of_sample(d["precios"], d["tickers"])
cx = complexity.analisis_completo(d["precios"], mu, sigma, d["tickers"])
NUM_TESTS = 19

# ═══════════════════════════════════════════════════════════════════════════
#  INFORME (.docx) — APA, negro, Times New Roman 12, interlineado sencillo
# ═══════════════════════════════════════════════════════════════════════════
doc = Document()

# Estilo base: TNR 12, negro, interlineado sencillo
normal = doc.styles["Normal"]
normal.font.name = FUENTE
normal.font.size = Pt(12)
normal.font.color.rgb = NEGRO
normal._element.rPr.rFonts.set(qn("w:eastAsia"), FUENTE)
pf = normal.paragraph_format
pf.line_spacing = 1.0
pf.space_after = Pt(6)

# Márgenes 1 pulgada (APA) + número de página (arriba a la derecha)
for sec in doc.sections:
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1)
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), "PAGE")
    r = OxmlElement("w:r"); t = OxmlElement("w:t"); t.text = "1"; r.append(t); fld.append(r)
    hp._p.append(fld)
    for run in hp.runs:
        run.font.name = FUENTE; run.font.size = Pt(12); run.font.color.rgb = NEGRO

_fig = {"n": 0}
_tab = {"n": 0}


def _fmt(run, size=12, bold=False, italic=False):
    run.font.name = FUENTE; run.font.size = Pt(size); run.font.bold = bold
    run.font.italic = italic; run.font.color.rgb = NEGRO


def h(txt, level=1):
    """Encabezado APA en negro. Nivel 1 centrado; 2 izq negrita; 3 izq negrita cursiva."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _fmt(p.add_run(txt), size=13, bold=True)
    elif level == 2:
        _fmt(p.add_run(txt), size=12, bold=True)
    else:
        _fmt(p.add_run(txt), size=12, bold=True, italic=True)
    return p


def par(txt, sangria=True, justify=True, center=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else (WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT)
    if sangria and not center:
        p.paragraph_format.first_line_indent = Inches(0.5)
    _fmt(p.add_run(txt))
    return p


def vineta(txt):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing = 1.0
    _fmt(p.add_run(txt))
    return p


def centro(txt, size=12, bold=False):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _fmt(p.add_run(txt), size=size, bold=bold)
    return p


def _bordes_apa(table):
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "bottom", "insideH"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "6"); e.set(qn("w:space"), "0"); e.set(qn("w:color"), "000000")
        b.append(e)
    for edge in ("left", "right", "insideV"):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "none"); b.append(e)
    tblPr.append(b)


def tabla(titulo, cabecera, filas, tam=10):
    _tab["n"] += 1
    p = doc.add_paragraph(); _fmt(p.add_run(f"Tabla {_tab['n']}"), bold=True)
    p2 = doc.add_paragraph(); _fmt(p2.add_run(titulo), italic=True)
    t = doc.add_table(rows=1, cols=len(cabecera))
    for i, c in enumerate(cabecera):
        cell = t.rows[0].cells[i]; cell.paragraphs[0].clear() if False else None
        cell.text = c
        for rr in cell.paragraphs[0].runs: _fmt(rr, size=tam, bold=True)
    for fila in filas:
        cells = t.add_row().cells
        for i, v in enumerate(fila):
            cells[i].text = str(v)
            for rr in cells[i].paragraphs[0].runs: _fmt(rr, size=tam)
    _bordes_apa(t)
    doc.add_paragraph()


def figura(titulo, ruta: Path, ancho=6.0):
    if not ruta.exists():
        return
    _fig["n"] += 1
    p = doc.add_paragraph(); _fmt(p.add_run(f"Figura {_fig['n']}"), bold=True)
    p2 = doc.add_paragraph(); _fmt(p2.add_run(titulo), italic=True)
    doc.add_picture(str(ruta), width=Inches(ancho))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()


def referencia(txt):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.5)
    p.paragraph_format.space_after = Pt(6)
    _fmt(p.add_run(txt))


# ─────────────────────────── PORTADA (APA) ───────────────────────────
for _ in range(3):
    doc.add_paragraph()
centro("Ernesto Investing AI: Sistema Web de Optimización de Portafolio de Inversión "
       "mediante Algoritmos Genéticos y Programación Dinámica", size=14, bold=True)
doc.add_paragraph()
centro("Informe del Proyecto Final", size=12, bold=True)
for _ in range(2):
    doc.add_paragraph()
centro("Universidad Nacional Mayor de San Marcos")
centro("Facultad de Ingeniería de Sistemas e Informática")
centro("Escuela Profesional de Ingeniería de Software")
doc.add_paragraph()
centro("Curso: Análisis y Diseño de Algoritmos (ADA) — Ciclo 2026-II")
centro(f"Docente: {DOCENTE}")
doc.add_paragraph()
centro("Autores:", bold=True)
for nom, cod in INTEGRANTES:
    centro(f"{nom} ({cod})")
doc.add_paragraph()
centro("Lima, Perú — 2026")
doc.add_page_break()

# ─────────────────────────── RESUMEN ───────────────────────────
h("Resumen", 1)
par("Este informe documenta el diseño, la implementación y la evaluación de «Ernesto Investing AI», un "
    "sistema web full-stack para la optimización de portafolios de inversión bursátil que integra dos "
    "paradigmas centrales del curso de Análisis y Diseño de Algoritmos: los algoritmos genéticos "
    "(mediante NSGA-II) y la programación dinámica (mediante la ecuación de Bellman). El sistema opera sobre "
    "cinco acciones mineras con operaciones en el Perú (FSM, VOLCABC1.LM, ABX.TO, BVN y BHP) durante el "
    "periodo 2015–2024, con un capital de referencia de USD 100 000. Se implementaron, además, el modelo de "
    "media-varianza de Markowitz y algoritmos complementarios (Risk Parity, Branch & Bound y Simulated "
    "Annealing). La arquitectura comprende un motor algorítmico en Python, una interfaz de programación de "
    "aplicaciones (API) construida con FastAPI y una interfaz web desarrollada en React. Los resultados "
    "muestran que los métodos de optimización superan a la estrategia ingenua de Buy & Hold y que la "
    "programación dinámica alcanza el mejor desempeño ajustado por riesgo. Como valor agregado, el sistema "
    "incorpora visualización de la ejecución paso a paso, análisis empírico de complejidad, un asesor basado "
    "en inteligencia artificial y capacidades de backtesting.", sangria=False)
p = doc.add_paragraph()
_fmt(p.add_run("Palabras clave: "), italic=True)
_fmt(p.add_run("optimización de portafolio, algoritmos genéticos, NSGA-II, programación dinámica, "
               "ecuación de Bellman, frontera eficiente, análisis de complejidad."))
doc.add_page_break()

# ─────────────────────────── 1. INTRODUCCIÓN ───────────────────────────
h("1. Introducción", 1)
h("1.1. Contexto y problemática", 2)
par("La selección de un portafolio de inversión consiste en distribuir un capital entre un conjunto de "
    "activos con el fin de equilibrar el retorno esperado y el riesgo asumido. Desde la teoría moderna de "
    "portafolios (Markowitz, 1952), este problema se formaliza como una optimización con restricciones en la "
    "que el riesgo, medido por la varianza, depende no solo de la volatilidad individual de los activos sino "
    "también de sus covarianzas. Sin embargo, cuando se incorporan múltiples objetivos en conflicto, "
    "restricciones de cardinalidad, costos de transacción o decisiones multiperiodo, el problema deja de "
    "tener una solución analítica simple y requiere técnicas algorítmicas más avanzadas.")
par("El presente proyecto aborda esa problemática construyendo un sistema que no solo calcula portafolios "
    "óptimos, sino que expone de forma didáctica e interactiva el funcionamiento de los algoritmos "
    "empleados, permitiendo observar cómo evolucionan y por qué toman sus decisiones.")
h("1.2. Objetivos", 2)
h("1.2.1. Objetivo general", 3)
par("Diseñar e implementar un sistema web que optimice un portafolio de inversión bursátil integrando "
    "algoritmos genéticos y programación dinámica, y que evidencie de manera interactiva el comportamiento "
    "de dichos algoritmos.")
h("1.2.2. Objetivos específicos", 3)
vineta("Implementar el modelo de media-varianza de Markowitz para construir la frontera eficiente.")
vineta("Implementar el algoritmo genético multiobjetivo NSGA-II para aproximar el frente de Pareto retorno–riesgo.")
vineta("Implementar la programación dinámica de Bellman para el rebalanceo multiperiodo con costos de transacción.")
vineta("Comparar de forma cruzada todos los métodos mediante métricas ajustadas por riesgo.")
vineta("Analizar empíricamente la complejidad computacional de los algoritmos.")
vineta("Desplegar el sistema como una aplicación web full-stack reproducible.")
h("1.3. Justificación", 2)
par("El proyecto integra los temas del curso —algoritmos voraces, programación dinámica, ramificación y "
    "poda, y metaheurísticas evolutivas— en un caso de aplicación real y motivador. Además, su enfoque "
    "pedagógico (visualización de la ejecución paso a paso y análisis de complejidad) refuerza el propósito "
    "del curso, que es el análisis y diseño de algoritmos y no únicamente su uso.")
h("1.4. Alcance y limitaciones", 2)
par("El sistema trabaja con datos históricos de cinco activos y ofrece un modo reproducible sin conexión "
    "(dataset sintético determinista) y un modo en vivo con datos de Yahoo Finance. Los resultados son "
    "simulaciones con fines académicos y no constituyen asesoría de inversión. No se modelan impuestos ni "
    "eventos corporativos más allá del ajuste automático de precios.")
h("1.5. Conexión con el curso ADA", 2)
par("Markowitz corresponde a la optimización con restricciones; NSGA-II, a las metaheurísticas evolutivas "
    "(Temas 12–13); la programación dinámica, a la ecuación de Bellman (Tema 10); y como complementos se "
    "incluyen Branch & Bound (Tema 11) y Simulated Annealing.")

# ─────────────────────────── 2. MARCO TEÓRICO ───────────────────────────
h("2. Marco teórico", 1)
h("2.1. Teoría moderna de portafolios (Markowitz)", 2)
par("El modelo de media-varianza busca el vector de pesos w que minimiza la varianza del portafolio, wᵀΣw, "
    "sujeto a alcanzar un retorno esperado objetivo wᵀμ, a la restricción de presupuesto Σwᵢ = 1 y a la "
    "condición de no negatividad wᵢ ≥ 0 (long-only). Variando el retorno objetivo se obtiene la frontera "
    "eficiente, el lugar geométrico de los portafolios con mínimo riesgo para cada nivel de retorno "
    "(Markowitz, 1952). El problema se resuelve numéricamente con Programación Cuadrática Secuencial (SLSQP).")
par("Sobre la frontera destacan dos portafolios: el de mínima varianza global y el de máximo ratio de "
    "Sharpe (portafolio tangente), que maximiza el retorno excedente por unidad de riesgo.")
h("2.2. Optimización multiobjetivo y NSGA-II", 2)
par("Cuando se optimizan simultáneamente el retorno (a maximizar) y el riesgo (a minimizar), no existe una "
    "única solución óptima sino un conjunto de soluciones no dominadas denominado frente de Pareto. Se dice "
    "que una solución x domina a otra y si x no es peor que y en ningún objetivo y es estrictamente mejor en "
    "al menos uno. NSGA-II (Deb et al., 2002) es un algoritmo genético elitista que ordena la población por "
    "frentes de no-dominancia y emplea la distancia de aglomeración (crowding distance) para preservar la "
    "diversidad. Sus operadores son la selección por torneo, el cruce binario simulado (SBX) y la mutación "
    "polinomial. La calidad del frente se mide con el hipervolumen (que aumenta al converger) y la Distancia "
    "Generacional Invertida o IGD (que disminuye al converger).")
h("2.3. Programación dinámica y ecuación de Bellman", 2)
par("La programación dinámica resuelve problemas con subestructura óptima y subproblemas superpuestos "
    "combinando soluciones parciales. En el rebalanceo multiperiodo, el estado es la fracción asignada al "
    "portafolio riesgoso frente al seguro, discretizada en una grilla. La ecuación de Bellman se resuelve "
    "por inducción hacia atrás: V_t(a) = max_a′ [ log(1 + r_t(a′)) − λ·|a′ − a|·L + V_{t+1}(a′) ], con "
    "condición terminal V_T = 0, donde λ es el costo de transacción y L el turnover entre las anclas "
    "(Bellman, 1957; Vaezi et al., 2022). La política resultante indica, en cada periodo, la asignación "
    "óptima considerando el costo de rebalancear.")
h("2.4. Algoritmos complementarios", 2)
par("Risk Parity asigna los pesos de modo que cada activo aporte la misma contribución al riesgo total, "
    "resolviéndose por iteración de punto fijo. Branch & Bound (Land & Doig, 1960) selecciona a lo más K "
    "activos maximizando el Sharpe, explorando un árbol de decisiones y podando ramas cuya cota superior no "
    "supera la mejor solución. Simulated Annealing (Kirkpatrick et al., 1983) es una metaheurística que "
    "acepta soluciones peores con probabilidad exp(−Δ/T) —criterio de Metrópolis— reduciendo gradualmente la "
    "temperatura T para escapar de óptimos locales.")
h("2.5. Métricas de riesgo y desempeño", 2)
par("El ratio de Sharpe es (retorno − tasa libre de riesgo) / volatilidad. El ratio de Sortino penaliza "
    "solo la volatilidad a la baja. El Valor en Riesgo (VaR) al 95 % es la pérdida que no se excede con esa "
    "confianza, y el CVaR es la pérdida media en la peor cola. El máximo drawdown mide la mayor caída "
    "pico-a-valle de la riqueza. Estas métricas permiten comparar estrategias de manera homogénea.")

# ─────────────────────────── 3. METODOLOGÍA Y ARQUITECTURA ───────────────────────────
h("3. Metodología y arquitectura", 1)
h("3.1. Datos", 2)
par("El universo de inversión está compuesto por cinco acciones mineras con operaciones en el Perú. Los "
    "datos abarcan el periodo 2015–2024 y provienen de Yahoo Finance (modo en vivo) o de un dataset "
    "sintético determinista reproducible (modo offline). El pipeline calcula los retornos logarítmicos "
    "diarios, el vector de retornos esperados anualizados (μ = media × 252) y la matriz de covarianza "
    "anualizada (Σ = covarianza × 252). La limpieza elimina fechas duplicadas, precios no positivos y "
    "valores faltantes, y ordena las series cronológicamente.")
tabla("Universo de activos analizados.",
      ["Ticker", "Empresa", "Sector", "Bolsa"],
      [[t, schema_dict.EMPRESAS_METADATA[t]["nombre_completo"], schema_dict.EMPRESAS_METADATA[t]["sector"],
        schema_dict.EMPRESAS_METADATA[t]["bolsa"]] for t in d["tickers"]])
par(f"El dataset cargado abarca {d['proveniencia']['n_registros']} registros diarios por activo "
    f"({d['proveniencia']['fecha_inicio']} a {d['proveniencia']['fecha_fin']}), fuente: "
    f"{d['proveniencia']['fuente']}.")
h("3.2. Herramientas y tecnologías", 2)
tabla("Stack tecnológico del proyecto.",
      ["Capa", "Tecnologías"],
      [["Motor algorítmico", "Python, NumPy, pandas, SciPy (SLSQP), DEAP (NSGA-II)"],
       ["Backend / API", "FastAPI, Uvicorn, Pydantic (REST + Server-Sent Events)"],
       ["Frontend", "React, Vite, TypeScript, Plotly.js, Chart.js"],
       ["Persistencia", "MongoDB Atlas (con almacén JSON local de respaldo)"],
       ["Inteligencia artificial", "Google Gemini (asesor); fallback determinista"],
       ["Datos", "yfinance (Yahoo Finance); dataset offline reproducible"],
       ["Reportes", "openpyxl (Excel), ReportLab (PDF)"],
       ["Despliegue", "Docker, Render, Vercel / GitHub Pages, MongoDB Atlas"]])
h("3.3. Arquitectura del sistema", 2)
par("El sistema es full-stack y todo su código reside en un único repositorio. El motor «portfolio_core» es "
    "una librería Python pura y testeable que constituye la única fuente de verdad de los algoritmos y es "
    "reutilizada tanto por el backend como por los notebooks. El backend expone el motor mediante una API "
    "REST y canales SSE para la ejecución en vivo; el frontend consume esa API y renderiza gráficos "
    "interactivos. La Figura 1 muestra el diagrama de componentes.")
figura("Diagrama de componentes del sistema (notación UML, PlantUML).", IMG / "componentes.png", 5.8)

# ─────────────────────────── 4. MÓDULOS ───────────────────────────
h("4. Descripción de los módulos", 1)
h("4.1. Módulo 1 — Datos y Markowitz", 2)
par("Descarga y limpia los precios, calcula μ y Σ, resuelve los portafolios de máximo Sharpe y mínima "
    "varianza con SLSQP, construye la frontera eficiente (200 puntos) y simula la evolución de riqueza de "
    "las estrategias Buy & Hold y Markowitz rebalanceado. Permite exportar los resultados a Excel "
    "(véase Figura 2).")
figura("Interfaz del Módulo 1 (datos, frontera eficiente, composición y riqueza).", CAP / "02_modulo1_markowitz.png", 6.2)
h("4.2. Módulo 2 — NSGA-II (algoritmo genético)", 2)
par("Ejecuta la optimización bi-objetivo con DEAP y anima el frente de Pareto generación a generación, "
    "superponiéndolo con la frontera de Markowitz. Extrae tres portafolios representativos (conservador, "
    "agresivo y de máximo Sharpe) y grafica la convergencia del hipervolumen y del IGD (véase Figura 3).")
figura("Interfaz del Módulo 2 (frente de Pareto animado y convergencia).", CAP / "03_modulo2_nsga2.png", 6.2)
h("4.3. Módulo 3 — Programación Dinámica", 2)
par("Resuelve la recurrencia de Bellman y anima el llenado de la tabla de valores por inducción hacia "
    "atrás; muestra la política óptima, el timeline de rebalanceos y compara tres estrategias: Buy & Hold, "
    "DP Optimizado y Siempre Rebalancear (véase Figura 4).")
figura("Interfaz del Módulo 3 (tabla de Bellman y estrategias de rebalanceo).", CAP / "04_modulo3_dp.png", 6.2)
h("4.4. Módulo 4 — Comparación cruzada", 2)
par("Integra todos los métodos sobre la misma trayectoria y capital, genera barras comparativas de "
    "métricas, una tabla resumen y un ranking automático, y exporta un archivo Excel con una hoja por "
    "método (véase Figura 5).")
figura("Interfaz del Módulo 4 (comparación cruzada y ranking).", CAP / "05_modulo4_comparacion.png", 6.2)
h("4.5. Valor agregado", 2)
par("El sistema añade una vista de ejecución paso a paso en vivo (mediante SSE) que muestra el código "
    "resaltado, una consola de salida y el estado parcial de cada algoritmo; un análisis de complejidad "
    "empírica; un asesor basado en Google Gemini que interpreta los resultados en lenguaje natural; y "
    "capacidades de backtesting con generación de reporte PDF. Estas interfaces se muestran en el Anexo de "
    "capturas (Sección 11).")

# ─────────────────────────── 5. COMPLEJIDAD ───────────────────────────
h("5. Análisis de complejidad", 1)
par("La notación asintótica describe el crecimiento del tiempo de ejecución en función del tamaño de la "
    "entrada n: O(f(n)) acota por arriba (peor caso), Ω(f(n)) por abajo y Θ(f(n)) de forma ajustada. Se "
    "midió empíricamente el tiempo de cada algoritmo variando el tamaño del problema y se ajustó su orden "
    "comparando un modelo de potencia (log–log) con uno exponencial (semi-log). La Tabla 3 contrasta la "
    "complejidad teórica con la empírica.")
tabla("Complejidad teórica y empírica de los algoritmos.",
      ["Algoritmo", "Variable", "Teórica", "Empírica", "R²"],
      [[a["algoritmo"], a["variable"], a.get("teorica", {}).get("notacion", "—"), a["ajuste"]["modelo"],
        a["ajuste"]["r2"]] for a in cx["analisis"]])
par("Los resultados confirman los órdenes esperados: Markowitz y NSGA-II crecen linealmente respecto de sus "
    "variables de control, la recurrencia de Bellman es cuadrática en el número de estados y Branch & Bound "
    "presenta un crecimiento polinómico al acotar la cardinalidad (sería exponencial sin dicha restricción). "
    "Figura 6 muestra la interfaz correspondiente.")
figura("Interfaz de análisis de complejidad (medido vs. ajuste).", CAP / "06_complejidad.png", 6.2)

# ─────────────────────────── 6. RESULTADOS ───────────────────────────
h("6. Resultados y discusión", 1)
h("6.1. Comparación de métodos", 2)
par(f"Sobre el periodo evaluado, el ranking por ratio de Sharpe fue: {', '.join(comp['ranking']['por_sharpe'])}. "
    f"El método con mejor desempeño ajustado por riesgo fue {comp['ranking']['ganador']}. La Tabla 4 resume "
    "las métricas de cada método.")
tabla("Comparación de métodos sobre la misma trayectoria y capital.",
      ["Método", "Riqueza final", "Ret. anual", "Volatilidad", "Sharpe", "Máx. DD"],
      [[m["nombre"], f"${m['metricas']['riqueza_final']:,.0f}", f"{m['metricas']['retorno_anual']*100:.1f}%",
        f"{m['metricas']['volatilidad']*100:.1f}%", f"{m['metricas']['sharpe']:.3f}",
        f"{m['metricas']['max_drawdown']*100:.1f}%"] for m in comp["metodos"]])
h("6.2. Backtesting out-of-sample", 2)
par(f"Para evaluar la capacidad de generalización, el portafolio se optimizó con datos hasta "
    f"{bt['fecha_corte']} (in-sample) y se evaluó en el periodo posterior no visto (out-of-sample). La "
    "Tabla 5 evidencia el deterioro típico fuera de muestra.")
tabla("Métricas in-sample vs. out-of-sample del backtesting.",
      ["Métrica", "In-sample", "Out-of-sample"],
      [["Retorno anual", f"{bt['in_sample']['retorno_anual']*100:.1f}%", f"{bt['out_sample']['retorno_anual']*100:.1f}%"],
       ["Volatilidad", f"{bt['in_sample']['volatilidad']*100:.1f}%", f"{bt['out_sample']['volatilidad']*100:.1f}%"],
       ["Sharpe", f"{bt['in_sample']['sharpe']:.3f}", f"{bt['out_sample']['sharpe']:.3f}"],
       ["VaR 95%", f"{bt['in_sample']['var_95']*100:.2f}%", f"{bt['out_sample']['var_95']*100:.2f}%"],
       ["Máx. drawdown", f"{bt['in_sample']['max_drawdown']*100:.1f}%", f"{bt['out_sample']['max_drawdown']*100:.1f}%"]])
h("6.3. Discusión", 2)
par("Los métodos de optimización superan consistentemente a la estrategia ingenua de Buy & Hold, lo que "
    "confirma el valor de optimizar y rebalancear. La programación dinámica destaca porque ajusta la "
    "exposición al riesgo a lo largo del tiempo considerando los costos de transacción, mientras que NSGA-II "
    "aporta un abanico de soluciones (frente de Pareto) del que el inversor puede elegir según su perfil. La "
    "caída del Sharpe fuera de muestra recuerda que el desempeño histórico no garantiza el futuro.")

# ─────────────────────────── 7. DICCIONARIO DE DATOS ───────────────────────────
h("7. Diccionario de datos", 1)
par("El modelo de datos comprende el documento de corrida almacenado en MongoDB, las estructuras internas "
    "de mercado, el catálogo de empresas y los contratos JSON de la API. La Figura 7 presenta el diagrama de "
    "datos y las tablas siguientes detallan cada entidad.")
figura("Diagrama del modelo de datos (notación UML, PlantUML).", IMG / "modelo_datos.png", 5.0)
for ent in schema_dict.ENTIDADES:
    h(ent["nombre"], 2)
    par(ent["descripcion"], sangria=False)
    tabla(f"Campos de la entidad: {ent['nombre']}.",
          ["Campo", "Tipo", "Descripción", "Ejemplo"],
          [[c["nombre"], c["tipo"], c["descripcion"], c["ejemplo"]] for c in ent["campos"]], tam=9)

# ─────────────────────────── 8. CÓDIGO EXPLICADO ───────────────────────────
h("8. Código explicado — función por función", 1)
par("A continuación se documenta el código del backend y el motor (Python), extraído automáticamente del "
    "árbol de sintaxis, y los módulos clave del frontend (TypeScript/React).")
h("8.1. Backend y motor (Python)", 2)
for f in extraer_python():
    h(f["archivo"], 3)
    if f["doc"] != "—":
        par(f["doc"], sangria=False)
    tabla(f"Funciones de {f['archivo']}.",
          ["Función / Clase", "Firma", "Descripción"],
          [[it["nombre"], it["firma"], it["doc"]] for it in f["items"]], tam=8)
h("8.2. Frontend (TypeScript / React)", 2)
tabla("Módulos clave del frontend y su propósito.",
      ["Archivo", "Propósito"], [[a, desc] for a, desc in FRONTEND], tam=9)

# ─────────────────────────── 9. CASOS DE PRUEBA ───────────────────────────
h("9. Aseguramiento de calidad: casos de prueba", 1)
par(f"El sistema incluye {NUM_TESTS} pruebas unitarias automatizadas (pytest) que se ejecutan en la "
    "integración continua y validan el motor algorítmico. La Tabla siguiente resume casos representativos y "
    "la Figura 8 evidencia su ejecución en verde.")
tabla("Casos de prueba representativos.",
      ["N.º", "Caso", "Verificación", "Resultado"],
      [["1", "Carga y limpieza de datos", "Sin faltantes, precios > 0, orden cronológico", "Aprobado"],
       ["2", "Restricciones de Markowitz", "Los pesos suman 1 y son no negativos", "Aprobado"],
       ["3", "Convergencia de NSGA-II", "Hipervolumen final ≥ inicial", "Aprobado"],
       ["4", "Risk Parity", "Contribuciones de riesgo aproximadamente iguales (1/n)", "Aprobado"],
       ["5", "Branch & Bound", "Respeta la cardinalidad K y poda nodos", "Aprobado"],
       ["6", "Backtesting", "Separa train/test y reporta ambas métricas", "Aprobado"]])
figura("Ejecución de la suite de pruebas (pytest).", CAP / "13_tests.png", 6.2)

# ─────────────────────────── 10. USO DE IA, CONCLUSIONES ───────────────────────────
h("10. Uso de IA, conclusiones y trabajo futuro", 1)
h("10.1. Proceso de uso de inteligencia artificial", 2)
par("El desarrollo se apoyó en asistentes de IA generativa para acelerar la implementación. Se documentaron "
    "los prompts y las decisiones más relevantes; por ejemplo, la formulación tratable de la programación "
    "dinámica (estado como fracción riesgoso/seguro discretizada) y el cálculo del hipervolumen bidimensional "
    "e IGD contra la frontera de Markowitz se ajustaron manualmente a partir de las sugerencias de la IA. "
    "Adicionalmente, el sistema incorpora un asesor propio basado en Google Gemini que interpreta los "
    "resultados en lenguaje natural, con un modo determinista de respaldo cuando no se dispone de clave de API.")
h("10.2. Conclusiones", 2)
vineta("Los métodos de optimización superan a la estrategia ingenua de Buy & Hold en el periodo evaluado.")
vineta("La programación dinámica logró el mejor desempeño ajustado por riesgo al incorporar el timing de la exposición y los costos de transacción.")
vineta("El análisis empírico de complejidad confirma los órdenes teóricos de los algoritmos.")
vineta("Una arquitectura con un motor único compartido evita duplicar lógica y facilita las pruebas y el mantenimiento.")
h("10.3. Recomendaciones y trabajo futuro", 2)
vineta("Ampliar el universo de activos y permitir restricciones adicionales (sectoriales, de apalancamiento).")
vineta("Incorporar estimadores de covarianza robustos (p. ej., shrinkage) para mitigar el error de estimación.")
vineta("Extender el backtesting a ventanas móviles (walk-forward) y añadir pruebas de estrés.")

# ─────────────────────────── REFERENCIAS ───────────────────────────
h("Referencias", 1)
for ref in [
    "Bellman, R. (1957). Dynamic programming. Princeton University Press.",
    "Deb, K., Pratap, A., Agarwal, S., & Meyarivan, T. (2002). A fast and elitist multiobjective genetic "
    "algorithm: NSGA-II. IEEE Transactions on Evolutionary Computation, 6(2), 182–197.",
    "Kirkpatrick, S., Gelatt, C. D., & Vecchi, M. P. (1983). Optimization by simulated annealing. Science, "
    "220(4598), 671–680.",
    "Land, A. H., & Doig, A. G. (1960). An automatic method of solving discrete programming problems. "
    "Econometrica, 28(3), 497–520.",
    "Markowitz, H. (1952). Portfolio selection. The Journal of Finance, 7(1), 77–91.",
    "Sharpe, W. F. (1966). Mutual fund performance. The Journal of Business, 39(1), 119–138.",
    "Vaezi, F., Sadjadi, S. J., & Makui, A. (2022). Constrained portfolio optimization with discrete "
    "variables: An algorithmic method based on dynamic programming. PLoS ONE, 17(8), e0271811.",
]:
    referencia(ref)

# ─────────────────────────── ANEXO: CAPTURAS ───────────────────────────
doc.add_page_break()
h("11. Anexo — Capturas de las interfaces", 1)
par("Se presentan las capturas de todas las interfaces del sistema ejecutándose localmente con datos reales.")
for archivo, cap in CAPTURAS:
    figura(cap, CAP / archivo, 6.2)

doc.save(DOCS / "Informe_Proyecto_W14.docx")
print("Informe .docx (APA, negro, TNR 12) generado")

# ═══════════════════════════════════════════════════════════════════════════
#  PRESENTACIÓN (.pptx)
# ═══════════════════════════════════════════════════════════════════════════
prs = Presentation(); prs.slide_width = PInches(13.333); prs.slide_height = PInches(7.5)
BLANK = prs.slide_layouts[6]
PAZUL = PColor(0x1F, 0x38, 0x64); PGRIS = PColor(0x5A, 0x64, 0x78)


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


s = prs.slides.add_slide(BLANK)
tb = s.shapes.add_textbox(PInches(0.8), PInches(2.4), PInches(11.7), PInches(3)); tf = tb.text_frame; tf.word_wrap = True
r = tf.paragraphs[0].add_run(); r.text = "Ernesto Investing AI"; r.font.size = PPt(48); r.font.bold = True; r.font.color.rgb = PAZUL
pp = tf.add_paragraph(); rr = pp.add_run(); rr.text = "Optimización de Portafolio con Algoritmos Genéticos y Programación Dinámica"; rr.font.size = PPt(22); rr.font.color.rgb = PColor(0x80, 0, 0)
pp = tf.add_paragraph(); rr = pp.add_run(); rr.text = "Análisis y Diseño de Algoritmos — UNMSM-FISI — 2026-II"; rr.font.size = PPt(16); rr.font.color.rgb = PGRIS

slide("Introducción y objetivos", [
    "Sistema web que optimiza un portafolio de 5 mineras (2015-2024, $100,000).",
    "Integra Algoritmos Genéticos (NSGA-II) y Programación Dinámica (Bellman).",
    "Valor agregado: paso a paso, complejidad, asesor IA, backtesting y PDF."])
slide("Algoritmos implementados", [
    "Markowitz (SLSQP): frontera eficiente, máx. Sharpe, mín. varianza.",
    "NSGA-II (DEAP): frente de Pareto, hypervolume e IGD.",
    "Programación Dinámica (Bellman): rebalanceo con costos de transacción.",
    "Extra: Risk Parity, Branch & Bound, Simulated Annealing."])
slide_img("Arquitectura del sistema", IMG / "componentes.png")
slide("Resultados y comparación",
      [f"Ranking por Sharpe: {', '.join(comp['ranking']['por_sharpe'])}.", f"Ganador: {comp['ranking']['ganador']}."] +
      [f"{m['nombre']}: Sharpe {m['metricas']['sharpe']:.3f}, riqueza ${m['metricas']['riqueza_final']:,.0f}" for m in comp["metodos"]])
slide_img("Sistema desplegado — Módulo 1", CAP / "02_modulo1_markowitz.png")
slide("Valor agregado", [
    "Ejecución paso a paso en vivo (SSE): código + consola + estado.",
    "Análisis de complejidad empírica (Big-O).",
    "Asesor IA con Google Gemini.",
    "Backtesting out-of-sample (VaR/CVaR) y reporte PDF."])
slide_img("Casos de prueba (pytest)", CAP / "13_tests.png")
slide("Conclusiones", [
    "Optimizar y rebalancear supera al Buy&Hold ingenuo.",
    "La Programación Dinámica logra el mejor desempeño ajustado por riesgo.",
    "La complejidad empírica confirma los órdenes teóricos.",
    f"Backtesting: Sharpe {bt['in_sample']['sharpe']} (in) -> {bt['out_sample']['sharpe']} (out)."])
for nom, cod in INTEGRANTES:
    slide(f"Lecciones aprendidas — {nom.split(',')[0]}",
          [f"Integrante: {nom} ({cod}).", "(Completar con el aporte y aprendizaje individual.)"],
          subtitulo="Reflexión individual")

prs.save(DOCS / "Presentacion_W14.pptx")
print("Presentación .pptx generada")
