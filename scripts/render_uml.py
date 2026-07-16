"""
Renderiza los diagramas PlantUML (.wsd) a PNG usando el servidor público de
PlantUML. Salida en docs/img/. Requiere conexión a internet.

Uso:  python scripts/render_uml.py
"""
from __future__ import annotations

import os
from pathlib import Path

from plantuml import PlantUML

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"
IMG = DOCS / "img"
IMG.mkdir(parents=True, exist_ok=True)

SERVIDOR = PlantUML(url="http://www.plantuml.com/plantuml/img/")

DIAGRAMAS = ["componentes.wsd", "modelo_datos.wsd"]


def main() -> None:
    for wsd in DIAGRAMAS:
        origen = DOCS / wsd
        destino = IMG / (origen.stem + ".png")
        if not origen.exists():
            print(f"  [!] no existe {origen}")
            continue
        try:
            texto = origen.read_text(encoding="utf-8")   # lectura UTF-8 explícita
            png = SERVIDOR.processes(texto)               # bytes PNG desde el servidor
            destino.write_bytes(png)
            print(f"  [ok] {wsd} -> {destino.name} ({len(png)} bytes)")
        except Exception as exc:  # pragma: no cover
            print(f"  [ERROR] {wsd}: {exc}")


if __name__ == "__main__":
    main()
