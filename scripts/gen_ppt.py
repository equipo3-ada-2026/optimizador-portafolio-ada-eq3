"""
Genera la Presentación (.pptx) COMPLETA según las directivas del curso:
16:9, fondo blanco, 7 capítulos, diagramas UML, >=5 test cases con capturas,
1 slide de lecciones aprendidas por integrante. Incluye imágenes y gráficos
reales del sistema (capturas de interfaces, UML y comparación).

Uso:  python scripts/gen_ppt.py
Requiere: docs/img/*.png y docs/capturas/*.png ya generados.
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

from portfolio_core import backtest, compare, data

DOCS = RAIZ / "docs"; IMG = DOCS / "img"; CAP = DOCS / "capturas"

AZUL = RGBColor(0x1F, 0x38, 0x64)
GRAN = RGBColor(0x80, 0x00, 0x00)
DORO = RGBColor(0xC5, 0x96, 0x1A)
GRIS = RGBColor(0x5A, 0x64, 0x78)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
NEGRO = RGBColor(0x1A, 0x1F, 0x2B)

DOCENTE = "Prof. Mg. Ing. Ernesto D. Cancho-Rodríguez, MBA — The George Washington University"
# (nombre, código, rol/foco, [lecciones aprendidas])
INTEGRANTES = [
    ("Arboleda Sánchez, Ericka Sofía", "24200047", "Markowitz y teoría de portafolios", [
        "Comprendí a fondo el modelo media-varianza: el riesgo depende de las covarianzas, no solo de la volatilidad individual.",
        "Aprendí a resolver optimización con restricciones (SLSQP) y a construir la frontera eficiente.",
        "Reforcé la importancia de validar los resultados con métricas (Sharpe, Sortino) antes de confiar en ellos."]),
    ("Bernilla Sánchez, Juan Diego", "24200049", "Algoritmo genético NSGA-II", [
        "Entendí la optimización multiobjetivo y la dominancia de Pareto: no hay un único óptimo, sino un frente.",
        "Aprendí a usar DEAP y los operadores genéticos (selección, cruce SBX, mutación).",
        "Comprendí cómo medir la convergencia con hypervolume e IGD."]),
    ("Cerna Sifuentes, Augusto Nicolás", "24200053", "Programación Dinámica (Bellman)", [
        "Comprendí la ecuación de Bellman aplicada a un problema real (rebalanceo multiperiodo).",
        "Aprendí a modelar el estado de forma tratable (discretización) para evitar la explosión combinatoria.",
        "Reforcé cómo los costos de transacción cambian la política óptima."]),
    ("López Padilla, Enzo Fabrizio", "24200165", "Backend / API (FastAPI)", [
        "Aprendí a construir una API REST con FastAPI y a exponer el motor de cálculo de forma limpia.",
        "Entendí los Server-Sent Events (SSE) para transmitir la ejecución de los algoritmos en vivo.",
        "Valoré los modelos Pydantic para tipar y documentar los contratos de la API."]),
    ("Rodríguez Pérez, Santiago de Jesús", "24200064", "Frontend / React", [
        "Aprendí a desarrollar una SPA con React + Vite + TypeScript y a consumir una API.",
        "Reforcé la visualización de datos con Plotly y la importancia de la claridad (tooltips, ayudas).",
        "Comprendí cómo animar los procesos para hacer visible el funcionamiento de un algoritmo."]),
    ("Anselmo Albornoz, Félix Moroni", "24200183", "Análisis de complejidad", [
        "Aprendí a medir empíricamente el tiempo de ejecución y a ajustar el orden de complejidad (log-log vs. semi-log).",
        "Comprendí la relación entre la teoría (O, Θ, Ω) y el comportamiento real de los algoritmos.",
        "Reforcé por qué la restricción de cardinalidad convierte un problema exponencial en polinómico."]),
    ("Goitia Peves, Angelo Diego", "24200184", "Algoritmos complementarios", [
        "Implementé y entendí Branch & Bound (poda por cota) y Simulated Annealing (criterio de Metrópolis).",
        "Aprendí Risk Parity y la idea de igualar la contribución de riesgo de cada activo.",
        "Comprendí las ventajas y limitaciones de cada paradigma al compararlos."]),
    ("Grijalva De La Cruz, Rony Smith", "24200058", "Datos y calidad", [
        "Aprendí a obtener y limpiar datos financieros (yfinance) y a calcular retornos, μ y Σ.",
        "Comprendí la importancia de un dataset reproducible (offline) para pruebas y demos.",
        "Reforcé el manejo de la calidad de datos: faltantes, duplicados y valores anómalos."]),
    ("Huamanchahua Huayanay, Óscar", "24200161", "Base de datos y persistencia", [
        "Aprendí a integrar MongoDB Atlas y a diseñar el documento de corrida con esquema versionado e índices.",
        "Comprendí la utilidad de un fallback local (JSON) para no depender de la nube en desarrollo.",
        "Reforcé buenas prácticas de seguridad: no versionar credenciales (.env, .gitignore)."]),
    ("Luera Collazos, Jeremy Alessandro", "24200185", "Asesor IA y backtesting", [
        "Aprendí a integrar un modelo de IA (Google Gemini) para interpretar resultados en lenguaje natural.",
        "Comprendí el backtesting out-of-sample y por qué el desempeño cae fuera de muestra.",
        "Reforcé métricas de riesgo avanzadas (VaR, CVaR, drawdown) y la generación de reportes PDF."]),
    ("Vargas Chota, Piero Carlinho", "24200085", "Integración y despliegue", [
        "Aprendí a contenerizar y desplegar un sistema full-stack (Docker, Render, Vercel).",
        "Comprendí la configuración de variables de entorno, CORS y la conexión frontend↔backend en producción.",
        "Reforcé el valor de la documentación (informe APA, diagramas UML) y del control de versiones (Git/GitHub)."]),
]
URLS = {
    "app": "https://optimizador-portafolio-ada-eq3.vercel.app",
    "api": "https://optimizador-portafolio-ada-eq3-api.onrender.com",
    "repo": "https://github.com/equipo3-ada-2026/optimizador-portafolio-ada-eq3",
}

# ── Resultados reales ──
d = data.preparar_datos()
comp = compare.comparar_metodos(d["precios"], d["mu"].to_numpy(), d["sigma"].to_numpy(), d["tickers"],
                                poblacion=80, generaciones=60)
bt = backtest.backtest_out_of_sample(d["precios"], d["tickers"])

prs = Presentation()
prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5


def _png_size(p: Path):
    with open(p, "rb") as f:
        f.read(16); return struct.unpack(">II", f.read(8))


def _fondo(slide, color):
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = color


def _txt(slide, x, y, w, h, texto, size, color, bold=False, align=PP_ALIGN.LEFT, italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = texto
    r.font.size = Pt(size); r.font.bold = bold; r.font.italic = italic
    r.font.color.rgb = color; r.font.name = "Calibri"
    return tb


def _barra(slide, titulo, subtitulo=None):
    # franja superior con acento dorado
    from pptx.enum.shapes import MSO_SHAPE
    barra = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(SW), Inches(1.15))
    barra.fill.solid(); barra.fill.fore_color.rgb = AZUL; barra.line.fill.background()
    linea = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.15), Inches(SW), Inches(0.08))
    linea.fill.solid(); linea.fill.fore_color.rgb = DORO; linea.line.fill.background()
    tf = barra.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.4); tf.margin_top = Inches(0.12)
    p = tf.paragraphs[0]; r = p.add_run(); r.text = titulo
    r.font.size = Pt(28); r.font.bold = True; r.font.color.rgb = BLANCO; r.font.name = "Calibri"
    if subtitulo:
        p2 = tf.add_paragraph(); r2 = p2.add_run(); r2.text = subtitulo
        r2.font.size = Pt(13); r2.font.color.rgb = RGBColor(0xC7, 0xD2, 0xE8); r2.font.name = "Calibri"


def slide_bullets(titulo, bullets, subtitulo=None):
    s = prs.slides.add_slide(BLANK); _fondo(s, BLANCO); _barra(s, titulo, subtitulo)
    tb = s.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.4)); tf = tb.text_frame; tf.word_wrap = True
    for i, b in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run(); r.text = "•  " + b; r.font.size = Pt(19); r.font.color.rgb = NEGRO; r.font.name = "Calibri"
        p.space_after = Pt(10)
    return s


def slide_imagen(titulo, ruta: Path, subtitulo=None, pie=None):
    s = prs.slides.add_slide(BLANK); _fondo(s, BLANCO); _barra(s, titulo, subtitulo)
    if ruta.exists():
        w, h = _png_size(ruta); aspect = w / h
        max_w, max_h = 12.0, 5.5
        if max_w / aspect <= max_h:
            width = max_w; height = max_w / aspect
        else:
            height = max_h; width = max_h * aspect
        left = (SW - width) / 2; top = 1.4 + (max_h - height) / 2
        s.shapes.add_picture(str(ruta), Inches(left), Inches(top), width=Inches(width))
    if pie:
        _txt(s, 0.6, 6.95, 12, 0.4, pie, 11, GRIS, italic=True, align=PP_ALIGN.CENTER)
    return s


def slide_imagen_bullets(titulo, ruta: Path, bullets, subtitulo=None):
    s = prs.slides.add_slide(BLANK); _fondo(s, BLANCO); _barra(s, titulo, subtitulo)
    if ruta.exists():
        w, h = _png_size(ruta); aspect = w / h
        max_w, max_h = 6.6, 5.4
        if max_w / aspect <= max_h:
            width = max_w; height = max_w / aspect
        else:
            height = max_h; width = max_h * aspect
        s.shapes.add_picture(str(ruta), Inches(0.5), Inches(1.4 + (max_h - height) / 2), width=Inches(width))
    tb = s.shapes.add_textbox(Inches(7.4), Inches(1.7), Inches(5.5), Inches(5.2)); tf = tb.text_frame; tf.word_wrap = True
    for i, b in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run(); r.text = "•  " + b; r.font.size = Pt(16); r.font.color.rgb = NEGRO; r.font.name = "Calibri"
        p.space_after = Pt(8)
    return s


def slide_tabla(titulo, cabecera, filas, subtitulo=None, img=None):
    s = prs.slides.add_slide(BLANK); _fondo(s, BLANCO); _barra(s, titulo, subtitulo)
    cols = len(cabecera); rows = len(filas) + 1
    tw = 7.2 if img else 12.0
    tabla = s.shapes.add_table(rows, cols, Inches(0.6), Inches(1.6), Inches(tw), Inches(0.4 * rows)).table
    for j, c in enumerate(cabecera):
        cell = tabla.cell(0, j); cell.text = c
        cell.fill.solid(); cell.fill.fore_color.rgb = AZUL
        for pr in cell.text_frame.paragraphs:
            for r in pr.runs: r.font.size = Pt(12); r.font.bold = True; r.font.color.rgb = BLANCO
    for i, fila in enumerate(filas, 1):
        for j, v in enumerate(fila):
            cell = tabla.cell(i, j); cell.text = str(v)
            for pr in cell.text_frame.paragraphs:
                for r in pr.runs: r.font.size = Pt(11); r.font.color.rgb = NEGRO
    if img and img.exists():
        w, h = _png_size(img); aspect = w / h
        width = 4.8; height = width / aspect
        s.shapes.add_picture(str(img), Inches(8.1), Inches(1.7), width=Inches(width))
    return s


def slide_divisor(num, titulo):
    s = prs.slides.add_slide(BLANK); _fondo(s, AZUL)
    from pptx.enum.shapes import MSO_SHAPE
    linea = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.0), Inches(4.0), Inches(3.0), Inches(0.08))
    linea.fill.solid(); linea.fill.fore_color.rgb = DORO; linea.line.fill.background()
    _txt(s, 1.0, 2.4, 11, 1.2, f"Capítulo {num}", 22, DORO, bold=True)
    _txt(s, 1.0, 3.1, 11.3, 1.6, titulo, 40, BLANCO, bold=True)
    return s


# ═══════════════════════════ PORTADA ═══════════════════════════
s = prs.slides.add_slide(BLANK); _fondo(s, AZUL)
from pptx.enum.shapes import MSO_SHAPE
acc = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(3.05), Inches(SW), Inches(0.09))
acc.fill.solid(); acc.fill.fore_color.rgb = DORO; acc.line.fill.background()
_txt(s, 0.8, 1.5, 11.7, 1.2, "Ernesto Investing AI", 46, BLANCO, bold=True, align=PP_ALIGN.CENTER)
_txt(s, 0.8, 3.2, 11.7, 1.0, "Sistema Web de Optimización de Portafolio con Algoritmos Genéticos y Programación Dinámica",
     22, DORO, align=PP_ALIGN.CENTER)
_txt(s, 0.8, 4.5, 11.7, 0.5, "Análisis y Diseño de Algoritmos — UNMSM-FISI — Ciclo 2026-II", 16,
     RGBColor(0xC7, 0xD2, 0xE8), align=PP_ALIGN.CENTER)
_txt(s, 0.8, 5.2, 11.7, 0.5, "Equipo 3", 18, BLANCO, bold=True, align=PP_ALIGN.CENTER)
_txt(s, 0.8, 5.7, 11.7, 0.6, DOCENTE, 12, RGBColor(0x9F, 0xB0, 0xD0), align=PP_ALIGN.CENTER)

# ═══════════ CAP 1: INTRODUCCIÓN ═══════════
slide_divisor(1, "Introducción y objetivos")
slide_bullets("Introducción", [
    "Problema: distribuir un capital entre activos equilibrando retorno y riesgo.",
    "Con múltiples objetivos, costos de transacción y decisiones multiperiodo, no hay solución analítica simple.",
    "Solución: un sistema web que optimiza el portafolio y muestra de forma interactiva cómo trabajan los algoritmos.",
    "Universo: 5 acciones mineras con operaciones en Perú (FSM, VOLCABC1.LM, ABX.TO, BVN, BHP), 2015–2024, capital $100,000.",
], subtitulo="Capítulo 1")
slide_bullets("Objetivos", [
    "General: optimizar un portafolio integrando algoritmos genéticos y programación dinámica.",
    "Implementar Markowitz (frontera eficiente) con SLSQP.",
    "Implementar NSGA-II (frente de Pareto retorno–riesgo).",
    "Implementar la programación dinámica de Bellman (rebalanceo con costos).",
    "Comparar los métodos y analizar su complejidad; desplegar el sistema en la nube.",
], subtitulo="Capítulo 1")

# ═══════════ CAP 2: MARCO TEÓRICO ═══════════
slide_divisor(2, "Marco teórico y algoritmos")
slide_bullets("Algoritmos implementados", [
    "Markowitz (media-varianza, SLSQP): frontera eficiente, máx. Sharpe, mín. varianza.",
    "NSGA-II (DEAP): optimización bi-objetivo, dominancia de Pareto, hypervolume e IGD.",
    "Programación Dinámica (Bellman): V_t(a)=máx_a′[log(1+r)−λ|a′−a|L+V_(t+1)]; rebalanceo con costos.",
    "Complementarios: Risk Parity, Branch & Bound (cardinalidad) y Simulated Annealing.",
], subtitulo="Capítulo 2")
slide_bullets("Métricas de riesgo y desempeño", [
    "Ratio de Sharpe: retorno excedente por unidad de volatilidad.",
    "Ratio de Sortino: penaliza solo el riesgo a la baja.",
    "VaR y CVaR 95%: pérdida potencial y pérdida media en la cola.",
    "Máximo Drawdown: mayor caída pico-a-valle de la riqueza.",
], subtitulo="Capítulo 2")

# ═══════════ CAP 3: ARQUITECTURA ═══════════
slide_divisor(3, "Arquitectura y tecnologías")
slide_imagen("Diagrama de componentes (UML)", IMG / "componentes.png",
             subtitulo="Capítulo 3", pie="Motor Python único (portfolio_core) expuesto por FastAPI y consumido por React y los notebooks.")
slide_imagen_bullets("Modelo de datos (UML)", IMG / "modelo_datos.png", [
    "Frontend: React + Vite + TypeScript (Plotly.js).",
    "Backend: FastAPI (REST + SSE).",
    "Motor: portfolio_core (Python, testeable).",
    "Persistencia: MongoDB Atlas.",
    "IA: Google Gemini (asesor).",
    "Datos: Yahoo Finance / dataset offline.",
], subtitulo="Capítulo 3")

# ═══════════ CAP 4: MÓDULOS ═══════════
slide_divisor(4, "Módulos y funcionalidades")
slide_imagen("Módulo 1 — Datos y Markowitz", CAP / "02_modulo1_markowitz.png", subtitulo="Capítulo 4",
             pie="Frontera eficiente, composición óptima y simulación de riqueza.")
slide_imagen("Módulo 2 — NSGA-II (algoritmo genético)", CAP / "03_modulo2_nsga2.png", subtitulo="Capítulo 4",
             pie="Frente de Pareto animado y convergencia (hypervolume / IGD).")
slide_imagen("Módulo 3 — Programación Dinámica", CAP / "04_modulo3_dp.png", subtitulo="Capítulo 4",
             pie="Tabla de Bellman animada y comparación de estrategias.")
slide_imagen("Módulo 4 — Comparación cruzada", CAP / "05_modulo4_comparacion.png", subtitulo="Capítulo 4",
             pie="Ranking automático de todos los métodos.")
slide_imagen("Valor agregado — Ejecución paso a paso", CAP / "10_paso_a_paso.png", subtitulo="Capítulo 4",
             pie="Código resaltado + consola + estado, en vivo (SSE).")
slide_imagen("Valor agregado — Asesor IA (Gemini)", CAP / "08_asesor_ia.png", subtitulo="Capítulo 4",
             pie="Interpreta los resultados en lenguaje natural.")

# ═══════════ CAP 5: RESULTADOS ═══════════
slide_divisor(5, "Resultados")
slide_tabla("Comparación de métodos", ["Método", "Sharpe", "Riqueza final", "Máx. DD"],
            [[m["nombre"], f"{m['metricas']['sharpe']:.3f}", f"${m['metricas']['riqueza_final']:,.0f}",
              f"{m['metricas']['max_drawdown']*100:.1f}%"] for m in comp["metodos"]],
            subtitulo=f"Ganador por Sharpe: {comp['ranking']['ganador']}", img=CAP / "05_modulo4_comparacion.png")
slide_imagen("Análisis de complejidad", CAP / "06_complejidad.png", subtitulo="Capítulo 5",
             pie="Complejidad empírica contrastada con la teórica (O(n), O(T·S²), etc.).")
slide_tabla("Backtesting out-of-sample", ["Métrica", "In-sample", "Out-of-sample"],
            [["Retorno anual", f"{bt['in_sample']['retorno_anual']*100:.1f}%", f"{bt['out_sample']['retorno_anual']*100:.1f}%"],
             ["Volatilidad", f"{bt['in_sample']['volatilidad']*100:.1f}%", f"{bt['out_sample']['volatilidad']*100:.1f}%"],
             ["Sharpe", f"{bt['in_sample']['sharpe']:.3f}", f"{bt['out_sample']['sharpe']:.3f}"],
             ["Máx. drawdown", f"{bt['in_sample']['max_drawdown']*100:.1f}%", f"{bt['out_sample']['max_drawdown']*100:.1f}%"]],
            subtitulo=f"Corte: {bt['fecha_corte']} — evidencia el deterioro fuera de muestra",
            img=CAP / "09_backtesting.png")

# ═══════════ CAP 6: PRUEBAS Y DESPLIEGUE ═══════════
slide_divisor(6, "Pruebas y despliegue")
slide_tabla("Casos de prueba (pytest)", ["N.º", "Caso", "Resultado"],
            [["1", "Carga y limpieza de datos", "Aprobado"],
             ["2", "Restricciones de Markowitz (Σw=1, w≥0)", "Aprobado"],
             ["3", "Convergencia de NSGA-II (HV↑)", "Aprobado"],
             ["4", "Risk Parity (contribuciones ~ iguales)", "Aprobado"],
             ["5", "Branch & Bound (cardinalidad K)", "Aprobado"],
             ["6", "Backtesting (train/test)", "Aprobado"]],
            subtitulo="19 pruebas unitarias en verde (CI)", img=CAP / "13_tests.png")
slide_bullets("Despliegue en la nube", [
    f"App (frontend, Vercel):  {URLS['app']}",
    f"API (backend, Render):  {URLS['api']}",
    f"Documentación API:  {URLS['api']}/docs",
    f"Repositorio (GitHub):  {URLS['repo']}",
    "Base de datos: MongoDB Atlas · Asesor IA: Google Gemini.",
], subtitulo="Capítulo 6 — sistema en producción")

# ═══════════ CAP 7: CONCLUSIONES ═══════════
slide_divisor(7, "Conclusiones")
slide_bullets("Conclusiones", [
    "Los métodos de optimización superan al Buy & Hold ingenuo.",
    "La Programación Dinámica logra el mejor desempeño ajustado por riesgo.",
    "El análisis empírico de complejidad confirma los órdenes teóricos.",
    "Un motor único compartido evita duplicar lógica y facilita pruebas y despliegue.",
    f"Backtesting: Sharpe {bt['in_sample']['sharpe']} (in) → {bt['out_sample']['sharpe']} (out).",
], subtitulo="Capítulo 7")
slide_bullets("Referencias", [
    "Markowitz, H. (1952). Portfolio Selection. The Journal of Finance, 7(1).",
    "Deb, K. et al. (2002). NSGA-II. IEEE Trans. Evolutionary Computation, 6(2).",
    "Bellman, R. (1957). Dynamic Programming. Princeton University Press.",
    "Vaezi, F. et al. (2022). Constrained portfolio optimization... PLoS ONE, 17(8).",
], subtitulo="Capítulo 7")

# ═══════════ LECCIONES APRENDIDAS (1 por integrante) ═══════════
slide_divisor("—", "Lecciones aprendidas")
for nom, cod, rol, lecciones in INTEGRANTES:
    s = prs.slides.add_slide(BLANK); _fondo(s, BLANCO)
    _barra(s, f"Lecciones aprendidas — {nom.split(',')[0]}", "Reflexión individual")
    _txt(s, 0.8, 1.5, 11.7, 0.5, f"{nom}  ·  {cod}", 18, AZUL, bold=True)
    _txt(s, 0.8, 2.1, 11.7, 0.5, f"Foco en el proyecto: {rol}", 14, GRAN, italic=True)
    tb = s.shapes.add_textbox(Inches(0.9), Inches(2.9), Inches(11.5), Inches(4.0)); tf = tb.text_frame; tf.word_wrap = True
    for i, l in enumerate(lecciones):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run(); r.text = "•  " + l
        r.font.size = Pt(17); r.font.color.rgb = NEGRO; r.font.name = "Calibri"
        p.space_after = Pt(10)

prs.save(DOCS / "Presentacion_Proyecto_W14.pptx")
print(f"Presentación generada con {len(prs.slides._sldIdLst)} slides")
