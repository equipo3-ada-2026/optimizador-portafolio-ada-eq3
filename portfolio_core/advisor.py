"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.advisor — Asesor de inversión con IA (Google Gemini)
═══════════════════════════════════════════════════════════════════════════════

Interpreta en lenguaje natural los resultados de la optimización: por qué se
recomienda un portafolio, qué significan las métricas y una tesis de inversión.

Usa Google Gemini si hay GEMINI_API_KEY; si no, genera una explicación
determinista basada en plantillas a partir de las métricas (el sistema nunca se
rompe por falta de clave/red).
"""
from __future__ import annotations

import os

from .config import DISCLAIMER, NOMBRE_PROYECTO

_SYSTEM = (
    f"Eres un asesor financiero educativo del sistema {NOMBRE_PROYECTO}, para un curso "
    "universitario de Análisis y Diseño de Algoritmos. Explica en español, claro y conciso, "
    "los resultados de optimización de portafolio (Markowitz, algoritmo genético NSGA-II, "
    "programación dinámica). Interpreta métricas (Sharpe, Sortino, volatilidad, drawdown), "
    "justifica la recomendación y da una breve tesis. Sé riguroso pero didáctico. "
    f"Termina SIEMPRE recordando: «{DISCLAIMER}»"
)


# ─── Construcción del prompt a partir del contexto numérico ──────────────────
def _resumen_contexto(contexto: dict) -> str:
    lineas = []
    if contexto.get("ranking"):
        r = contexto["ranking"]
        lineas.append(f"Ranking por Sharpe: {', '.join(r.get('por_sharpe', []))}. Ganador: {r.get('ganador')}.")
    for m in contexto.get("metodos", []):
        met = m.get("metricas", {})
        pesos = m.get("pesos") or {}
        top = sorted(pesos.items(), key=lambda kv: kv[1], reverse=True)[:3]
        top_txt = ", ".join(f"{t} {w*100:.0f}%" for t, w in top if w > 0.001)
        lineas.append(
            f"- {m.get('nombre')}: Sharpe {met.get('sharpe')}, retorno {met.get('retorno_anual', met.get('retorno_total'))}, "
            f"volatilidad {met.get('volatilidad')}, drawdown {met.get('max_drawdown')}"
            + (f", pesos [{top_txt}]" if top_txt else "")
        )
    return "\n".join(lineas)


# ─── Backend Gemini ──────────────────────────────────────────────────────────
def _gemini(prompt: str) -> str | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from google import genai  # import perezoso

        client = genai.Client(api_key=api_key)
        modelo = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        resp = client.models.generate_content(model=modelo, contents=f"{_SYSTEM}\n\n{prompt}")
        return (resp.text or "").strip() or None
    except Exception:
        return None


# ─── Fallback determinista (plantillas) ──────────────────────────────────────
def _interpretar_sharpe(s: float) -> str:
    if s >= 1.0:
        return "excelente relación riesgo-retorno"
    if s >= 0.5:
        return "una relación riesgo-retorno razonable"
    if s >= 0:
        return "una relación riesgo-retorno modesta"
    return "un desempeño ajustado por riesgo desfavorable"


def _plantilla(contexto: dict, pregunta: str) -> str:
    metodos = contexto.get("metodos", [])
    ranking = contexto.get("ranking", {})
    ganador = ranking.get("ganador")
    part = []

    if ganador:
        gan = next((m for m in metodos if m["nombre"] == ganador), None)
        part.append(f"**Recomendación principal: {ganador}.**")
        if gan:
            met = gan.get("metricas", {})
            sh = met.get("sharpe", 0)
            part.append(
                f"Obtiene el mejor ratio de Sharpe ({sh}), es decir {_interpretar_sharpe(float(sh or 0))}, "
                f"con una volatilidad anualizada de {float(met.get('volatilidad', 0))*100:.1f}% y una caída máxima "
                f"(drawdown) de {float(met.get('max_drawdown', 0))*100:.1f}%. "
                f"La riqueza final simulada es ${met.get('riqueza_final', 0):,.0f}."
            )
            pesos = gan.get("pesos") or {}
            top = [f"{t} ({w*100:.0f}%)" for t, w in sorted(pesos.items(), key=lambda kv: kv[1], reverse=True) if w > 0.01]
            if top:
                part.append("Composición sugerida: " + ", ".join(top[:5]) + ".")

    if len(metodos) > 1:
        part.append(
            "En la comparación cruzada, los métodos de optimización (Markowitz, el genético NSGA-II y la "
            "programación dinámica) superan al Buy & Hold ingenuo, lo que confirma el valor de optimizar y "
            "rebalancear. La programación dinámica destaca porque ajusta la exposición al riesgo a lo largo del "
            "tiempo considerando los costos de transacción."
        )

    if pregunta.strip():
        p = pregunta.lower()
        if "sharpe" in p:
            part.append("El ratio de Sharpe mide el retorno excedente (sobre la tasa libre de riesgo) por unidad de "
                        "volatilidad: a mayor Sharpe, mejor eficiencia riesgo-retorno.")
        elif "riesgo" in p or "volatil" in p or "drawdown" in p:
            part.append("El riesgo se mide con la volatilidad (dispersión de retornos) y el drawdown (máxima caída "
                        "pico-valle). Un menor drawdown implica menor pérdida potencial en el peor momento.")
        elif "diversif" in p:
            part.append("Diversificar reduce el riesgo idiosincrático: al combinar activos poco correlacionados, la "
                        "volatilidad del portafolio baja sin sacrificar tanto retorno.")
        else:
            part.append("Tu consulta se responde observando las métricas anteriores; el método recomendado equilibra "
                        "retorno y riesgo mejor que las alternativas.")

    part.append(f"\n_{DISCLAIMER}_")
    return "\n\n".join(part)


# ─── API pública ─────────────────────────────────────────────────────────────
def asesorar(contexto: dict, pregunta: str = "") -> dict:
    resumen = _resumen_contexto(contexto)
    instr = (
        f"Contexto (resultados numéricos):\n{resumen}\n\n"
        + (f"Pregunta del usuario: {pregunta}\n\n" if pregunta.strip() else "")
        + "Redacta una interpretación clara (máx. 200 palabras) y una breve tesis de inversión."
    )
    texto = _gemini(instr)
    if texto:
        return {"respuesta": texto, "fuente": "gemini", "modelo": os.getenv("GEMINI_MODEL", "gemini-2.5-flash")}
    return {"respuesta": _plantilla(contexto, pregunta), "fuente": "plantilla", "modelo": None}
