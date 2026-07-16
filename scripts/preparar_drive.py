"""
Arma la carpeta de entrega para Google Drive con la nomenclatura del curso:
    Eq3.W14 Proyecto Optimizacion GA DP/
con los entregables (informe, PPT, notebooks, diagramas, capturas, documentos),
un zip del código fuente (git archive — sin secretos ni node_modules/venv) y los
archivos de enlaces. Genera también un .zip de toda la carpeta, listo para subir.

Uso:  python scripts/preparar_drive.py
Salida (ignorada por git):  entrega_drive/
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"
OUT = RAIZ / "entrega_drive"
DEST = OUT / "Eq3.W14 Proyecto Optimizacion GA DP"

URLS = (
    "ENLACES DEL PROYECTO — Equipo 3 (ADA 2026-II)\n\n"
    "Sistema Web (frontend):  https://optimizador-portafolio-ada-eq3.vercel.app\n"
    "API (backend):           https://optimizador-portafolio-ada-eq3-api.onrender.com\n"
    "Documentación API:       https://optimizador-portafolio-ada-eq3-api.onrender.com/docs\n"
    "Repositorio GitHub:      https://github.com/equipo3-ada-2026/optimizador-portafolio-ada-eq3\n"
)
VIDEO = "Video Expo/Demo del sistema desplegado (YouTube):\n[pegar URL cuando se suba el video]\n"


def _copiar(origen: Path, destino: Path):
    destino.parent.mkdir(parents=True, exist_ok=True)
    if origen.exists():
        shutil.copy2(origen, destino)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    DEST.mkdir(parents=True)

    # Documentos principales
    _copiar(DOCS / "Informe_Proyecto_W14.docx", DEST / "Informe_Proyecto_W14.docx")
    _copiar(DOCS / "Presentacion_Proyecto_W14.pptx", DEST / "Presentacion_Proyecto_W14.pptx")
    _copiar(RAIZ / "README.md", DEST / "README.md")

    # Notebooks (ejecutados)
    for nb in sorted((RAIZ / "notebooks").glob("*.ipynb")):
        _copiar(nb, DEST / "notebooks" / nb.name)

    # Diagramas UML (fuente + PNG)
    for f in list(DOCS.glob("*.wsd")) + list((DOCS / "img").glob("*.png")):
        _copiar(f, DEST / "diagramas" / f.name)

    # Capturas de interfaces
    for f in sorted((DOCS / "capturas").glob("*.png")):
        _copiar(f, DEST / "capturas" / f.name)

    # Documentos de apoyo (sin credenciales privadas)
    for nombre in ["codigo_explicado.md", "diccionario_datos.md", "DESPLIEGUE.md",
                   "guion_video.md", "credenciales_template.txt"]:
        _copiar(DOCS / nombre, DEST / "documentos" / nombre)

    # Archivos de enlaces (nomenclatura exacta del curso, Sección 8.1)
    (DEST / "URL_sistema_desplegado.txt").write_text(URLS, encoding="utf-8")
    (DEST / "Link_a_Video_Expo_Demo_sistema_desplegado_YT.txt").write_text(VIDEO, encoding="utf-8")

    # Carpeta de código: la directiva la llama 'streamlit/'; nuestro stack es React+FastAPI.
    sistema = DEST / "sistema (React+FastAPI, equivalente a streamlit)"
    sistema.mkdir(parents=True, exist_ok=True)
    _copiar(RAIZ / "requirements.txt", sistema / "requirements.txt")
    _copiar(RAIZ / "README.md", sistema / "README.md")
    (sistema / "NOTA.txt").write_text(
        "El proyecto usa React (frontend) + FastAPI (backend) en lugar de Streamlit, "
        "opción avalada por las Indicaciones Adicionales V3 (que admiten GitHub Pages / Streamlit / "
        "ngrok y listan FastAPI + MongoDB). El código fuente completo está en 'codigo_fuente.zip' "
        "(equivalente a app.py + pages/) y también en el repositorio de GitHub.\n", encoding="utf-8")
    # Código fuente completo (solo archivos versionados: sin .env, node_modules, venv)
    subprocess.run(["git", "archive", "--format=zip", "-o", str(sistema / "codigo_fuente.zip"), "HEAD"],
                   cwd=RAIZ, check=True)

    # Zip de toda la carpeta de entrega
    zip_final = shutil.make_archive(str(OUT / DEST.name), "zip", root_dir=OUT, base_dir=DEST.name)

    print("Carpeta de entrega:", DEST)
    print("Zip listo para subir:", zip_final)
    for p in sorted(DEST.rglob("*")):
        if p.is_file():
            print("   ", p.relative_to(DEST).as_posix(), f"({p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
