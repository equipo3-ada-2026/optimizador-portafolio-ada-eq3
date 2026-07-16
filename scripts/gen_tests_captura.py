"""
Ejecuta pytest -v y renderiza su salida como imagen (docs/capturas/13_tests.png)
para incluirla como evidencia de casos de prueba en el informe/PPT.

Uso:  python scripts/gen_tests_captura.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RAIZ = Path(__file__).resolve().parent.parent
OUT = RAIZ / "docs" / "capturas"
OUT.mkdir(parents=True, exist_ok=True)


def main() -> None:
    res = subprocess.run([sys.executable, "-m", "pytest", "-v", "--no-header"],
                         cwd=RAIZ, capture_output=True, text=True)
    salida = res.stdout + ("\n" + res.stderr if res.stderr else "")
    # nos quedamos con las líneas de test y el resumen
    lineas = [l for l in salida.splitlines()
              if "::" in l or "passed" in l or "failed" in l or l.startswith("=")]
    texto = "\n".join(lineas[-40:]) or salida[-3000:]

    fig = plt.figure(figsize=(11, max(4, 0.28 * (texto.count(chr(10)) + 2))))
    fig.patch.set_facecolor("#0f1b33")
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.text(0.02, 0.98, "$ pytest -v\n" + texto, family="monospace", fontsize=10,
            color="#cfe3d8", va="top", ha="left", transform=ax.transAxes)
    fig.savefig(OUT / "13_tests.png", dpi=130, facecolor=fig.get_facecolor())
    print(f"Captura de tests -> {OUT / '13_tests.png'} (returncode pytest={res.returncode})")


if __name__ == "__main__":
    main()
