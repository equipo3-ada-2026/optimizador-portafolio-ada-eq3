"""
Capturas automáticas de TODAS las interfaces del sistema (Playwright + Chromium).
Requiere el sistema corriendo: backend en :8000 y frontend (dev) en :5173.

Uso:
  1) uvicorn backend.main:app --port 8000
  2) (en frontend/) npm run dev
  3) python scripts/capturas.py
Salida: docs/capturas/*.png
"""
from __future__ import annotations

import time
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "http://localhost:5173/#"
OUT = Path(__file__).resolve().parent.parent / "docs" / "capturas"
OUT.mkdir(parents=True, exist_ok=True)

# (nombre, ruta, [botones a clickear], selector a esperar tras clicks)
PAGINAS = [
    ("01_inicio", "/", [], None),
    ("02_modulo1_markowitz", "/modulo1", ["Cargar Datos", "Ejecutar Optimizador"], ".js-plotly-plot"),
    ("03_modulo2_nsga2", "/modulo2", ["Ejecutar NSGA-II"], ".js-plotly-plot"),
    ("04_modulo3_dp", "/modulo3", ["Ejecutar DP"], ".js-plotly-plot"),
    ("05_modulo4_comparacion", "/modulo4", ["Ejecutar comparación"], ".js-plotly-plot"),
    ("06_complejidad", "/complejidad", ["Ejecutar benchmark"], ".js-plotly-plot"),
    ("07_fundamentos", "/fundamentos", [], None),
    ("08_asesor_ia", "/asesor", ["Analizar mi portafolio"], None),
    ("09_backtesting", "/reporte", ["Ejecutar backtesting"], ".js-plotly-plot"),
    ("10_paso_a_paso", "/pasoapaso", [], None),
    ("11_historial", "/historial", [], None),
    ("12_modelo_datos", "/modelo-datos", [], "table"),
]


def capturar(page, nombre, ruta, botones, espera):
    print(f"  → {nombre} ({ruta})")
    page.goto(BASE + ruta, wait_until="networkidle", timeout=30000)
    page.wait_for_timeout(800)
    for b in botones:
        try:
            page.click(f"button:has-text(\"{b}\")", timeout=15000)
            page.wait_for_timeout(500)
        except Exception as e:
            print(f"      (aviso: botón '{b}' no clickeado: {e})")
    if espera:
        try:
            page.wait_for_selector(espera, timeout=90000)
            page.wait_for_timeout(1500)  # dar tiempo a renderizar gráficos
        except Exception as e:
            print(f"      (aviso: no apareció '{espera}': {e})")
    page.screenshot(path=str(OUT / f"{nombre}.png"), full_page=True)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1360, "height": 900})
        for nombre, ruta, botones, espera in PAGINAS:
            try:
                capturar(page, nombre, ruta, botones, espera)
            except Exception as e:
                print(f"      ❌ error en {nombre}: {e}")

        # Captura extra: modal de definición de algoritmo (Fundamentos)
        try:
            page.goto(BASE + "/fundamentos", wait_until="networkidle")
            page.wait_for_timeout(600)
            page.click("button:has-text(\"Ver definición\")", timeout=10000)
            page.wait_for_selector(".modal-box", timeout=8000)
            page.wait_for_timeout(500)
            page.screenshot(path=str(OUT / "07b_modal_algoritmo.png"))
        except Exception as e:
            print(f"      (aviso: modal no capturado: {e})")

        browser.close()
    print(f"✅ Capturas en {OUT}")


if __name__ == "__main__":
    main()
