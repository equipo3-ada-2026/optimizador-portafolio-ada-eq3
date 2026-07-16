"""
Genera docs/codigo_explicado.md: explicación FUNCIÓN POR FUNCIÓN del backend/motor
(Python, extraído con ast) y de los módulos clave del frontend (TS/TSX, curado).

Uso:  python scripts/gen_codigo_explicado.py
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PY_DIRS = ["portfolio_core", "backend"]
FRONT_DIR = RAIZ / "frontend" / "src"

# Declaraciones de funciones/componentes en TS/TSX (con comentario previo opcional).
_DECL = re.compile(
    r"(?P<comment>(?:^[ \t]*//.*\n)*)"
    r"^[ \t]*(?:export\s+)?(?:default\s+)?"
    r"(?:"
    r"(?:async\s+)?function\s+(?P<fname>[A-Za-z0-9_]+)\s*\((?P<fargs>[^)]*)\)"
    r"|(?:const|let)\s+(?P<cname>[A-Za-z0-9_]+)\s*(?::\s*[^=]+?)?=\s*(?:async\s+)?\((?P<cargs>[^)]*)\)\s*(?::[^=]+?)?=>"
    r")",
    re.MULTILINE,
)


def _short(txt: str, n: int = 70) -> str:
    t = " ".join(txt.split())
    return t if len(t) <= n else t[: n - 1] + "…"


def extraer_frontend() -> list[dict]:
    """Funciones/componentes del frontend (TS/TSX) por archivo, vía regex."""
    resultado = []
    archivos = sorted(FRONT_DIR.rglob("*.ts")) + sorted(FRONT_DIR.rglob("*.tsx"))
    for path in archivos:
        if path.name.endswith(".d.ts"):
            continue
        src = path.read_text(encoding="utf-8")
        m0 = re.match(r"[ \t]*//[ \t]*(.*)", src)      # 1ra línea de comentario del archivo
        filedoc = m0.group(1).strip() if m0 else "—"
        items = []
        for m in _DECL.finditer(src):
            nombre = m.group("fname") or m.group("cname")
            args = (m.group("fargs") or m.group("cargs") or "").strip()
            coment = [l.strip().lstrip("/").strip() for l in (m.group("comment") or "").splitlines() if l.strip()]
            items.append({"nombre": nombre, "firma": f"{nombre}({_short(args)})",
                          "doc": coment[-1] if coment else "—"})
        if items:
            resultado.append({"archivo": path.relative_to(RAIZ).as_posix(), "doc": filedoc, "items": items})
    return resultado


def _sig(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    args = ast.unparse(node.args)
    ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
    return f"{node.name}({args}){ret}"


def _doc1(node) -> str:
    d = ast.get_docstring(node)
    if not d:
        return "—"
    for line in d.strip().split("\n"):
        s = line.strip().strip("═─—-·•=").strip()
        if s and any(ch.isalpha() for ch in s):
            return " ".join(s.split())
    return "—"


def extraer_python() -> list[dict]:
    """Datos estructurados por archivo Python: {archivo, doc, items:[{nombre, firma, doc}]}."""
    archivos = []
    for d in PY_DIRS:
        archivos += sorted((RAIZ / d).rglob("*.py"))
    resultado = []
    for path in archivos:
        if path.name == "__init__.py":
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        items = []
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                items.append({"nombre": node.name, "firma": _sig(node), "doc": _doc1(node)})
            elif isinstance(node, ast.ClassDef):
                items.append({"nombre": f"clase {node.name}", "firma": "", "doc": _doc1(node)})
                for m in node.body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        items.append({"nombre": f"{node.name}.{m.name}", "firma": _sig(m), "doc": _doc1(m)})
        if items:
            resultado.append({"archivo": path.relative_to(RAIZ).as_posix(), "doc": _doc1(tree), "items": items})
    return resultado


def _explicar_py(path: Path) -> list[str]:
    src = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    rel = path.relative_to(RAIZ).as_posix()
    out = [f"### `{rel}`", "", f"*{_doc1(tree)}*", "", "| Función / Clase | Firma | Qué hace |", "|---|---|---|"]
    n = 0
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.append(f"| `{node.name}` | `{_sig(node)}` | {_doc1(node)} |")
            n += 1
        elif isinstance(node, ast.ClassDef):
            out.append(f"| **clase `{node.name}`** | — | {_doc1(node)} |")
            n += 1
            for m in node.body:
                if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    out.append(f"| &nbsp;&nbsp;`{node.name}.{m.name}` | `{_sig(m)}` | {_doc1(m)} |")
                    n += 1
    out.append("")
    return out if n else []


FRONTEND = [
    ("frontend/src/api/client.ts", "Cliente HTTP tipado (axios) y helpers de descarga/SSE hacia el backend."),
    ("frontend/src/api/types.ts", "Tipos TypeScript espejo de los contratos JSON de la API."),
    ("frontend/src/context/ParamsContext.tsx", "Estado global de los parámetros (tickers, fechas, capital, algoritmos)."),
    ("frontend/src/components/Layout.tsx", "Estructura general: sidebar + panel de datos + ruta activa."),
    ("frontend/src/components/Sidebar.tsx", "Navegación del sistema."),
    ("frontend/src/components/PanelDatos.tsx", "Vista aparte (colapsable) para configurar los datos del portafolio."),
    ("frontend/src/components/PanelParametros.tsx", "Sliders de parámetros de cada algoritmo, en su propio módulo."),
    ("frontend/src/components/Plot.tsx", "Envoltura de Plotly.js con el tema del proyecto."),
    ("frontend/src/components/ui.tsx", "Componentes reutilizables: Card, Metric, Info (tooltip), HelpBox, Stepper."),
    ("frontend/src/components/Modal.tsx", "Ventana flotante genérica (overlay, cierre con Esc/clic fuera)."),
    ("frontend/src/components/ModalAlgoritmo.tsx", "Ventana flotante con la definición detallada de un algoritmo."),
    ("frontend/src/components/TarjetaTeoria.tsx", "Tarjeta 'Fundamento' por módulo, con botón que abre el modal."),
    ("frontend/src/data/algoritmos.ts", "Fichas detalladas de cada algoritmo (para el modal y Fundamentos)."),
    ("frontend/src/data/fundamentos.ts", "Definiciones teóricas de ADA por sección y por módulo."),
    ("frontend/src/data/glosario.ts", "Glosario término→definición usado por los tooltips."),
    ("frontend/src/pages/Modulo1.tsx", "Página del Módulo 1: datos y Markowitz."),
    ("frontend/src/pages/Modulo2.tsx", "Página del Módulo 2: NSGA-II con frente de Pareto animado."),
    ("frontend/src/pages/Modulo3.tsx", "Página del Módulo 3: DP con tabla de Bellman animada."),
    ("frontend/src/pages/Modulo4.tsx", "Página del Módulo 4: comparación cruzada y ranking."),
    ("frontend/src/pages/PasoAPaso.tsx", "Ejecución paso a paso (SSE): código + consola + estado."),
    ("frontend/src/pages/Complejidad.tsx", "Análisis de complejidad empírica vs. teórica."),
    ("frontend/src/pages/Fundamentos.tsx", "Fundamentos de ADA: fichas de algoritmos y glosario."),
    ("frontend/src/pages/Asesor.tsx", "Asesor IA (chat con Gemini)."),
    ("frontend/src/pages/Reporte.tsx", "Backtesting out-of-sample y descarga de reporte PDF."),
    ("frontend/src/pages/ModeloDatos.tsx", "Diccionario de datos servido por la API."),
]


def main() -> None:
    out = ["# Código explicado — función por función",
           "",
           "Documentación de referencia del código Python (backend/motor, extraído automáticamente "
           "con `ast`) y de los módulos clave del frontend (TypeScript/React).",
           "", "## Backend y motor (Python)", ""]
    archivos = []
    for d in PY_DIRS:
        archivos += sorted((RAIZ / d).rglob("*.py"))
    for path in archivos:
        if path.name == "__init__.py":
            continue
        out += _explicar_py(path)

    out += ["## Frontend (TypeScript / React) — función por función", ""]
    for f in extraer_frontend():
        out += [f"### `{f['archivo']}`", ""]
        if f["doc"] != "—":
            out += [f"*{f['doc']}*", ""]
        out += ["| Función / Componente | Firma | Qué hace |", "|---|---|---|"]
        for it in f["items"]:
            out.append(f"| `{it['nombre']}` | `{it['firma']}` | {it['doc']} |")
        out.append("")

    destino = RAIZ / "docs" / "codigo_explicado.md"
    destino.write_text("\n".join(out), encoding="utf-8")
    print(f"Generado {destino} ({len(out)} líneas)")


if __name__ == "__main__":
    main()
