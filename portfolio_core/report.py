"""
═══════════════════════════════════════════════════════════════════════════════
  portfolio_core.report — Generación de reporte PDF profesional (reportlab)
═══════════════════════════════════════════════════════════════════════════════

Construye un informe PDF con la comparación de métodos, el portafolio recomendado
y el backtesting out-of-sample. Devuelve los bytes del PDF.
"""
from __future__ import annotations

import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

from .config import DISCLAIMER, NOMBRE_PROYECTO, SUBTITULO_PROYECTO

AZUL = colors.HexColor("#1F3864")
GRANATE = colors.HexColor("#800000")
DORADO = colors.HexColor("#C5961A")


def _estilos():
    ss = getSampleStyleSheet()
    ss.add(ParagraphStyle("Titulo", parent=ss["Title"], textColor=AZUL, fontSize=20))
    ss.add(ParagraphStyle("Sub", parent=ss["Normal"], textColor=GRANATE, fontSize=11, spaceAfter=10))
    ss.add(ParagraphStyle("H2", parent=ss["Heading2"], textColor=AZUL, fontSize=13, spaceBefore=12))
    ss.add(ParagraphStyle("Nota", parent=ss["Normal"], fontSize=8, textColor=colors.grey))
    return ss


def _tabla(datos, anchos=None):
    t = Table(datos, colWidths=anchos)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5fb")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d5dced")),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def generar_pdf(datos: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=1.6 * cm, bottomMargin=1.6 * cm,
                            leftMargin=1.8 * cm, rightMargin=1.8 * cm,
                            title=f"Reporte {NOMBRE_PROYECTO}")
    ss = _estilos()
    S = []

    S.append(Paragraph(NOMBRE_PROYECTO, ss["Titulo"]))
    S.append(Paragraph(SUBTITULO_PROYECTO, ss["Sub"]))
    p = datos.get("parametros", {})
    S.append(Paragraph(
        f"Tickers: {', '.join(datos.get('tickers', []))} &nbsp;|&nbsp; Periodo: {p.get('inicio','')} a {p.get('fin','')} "
        f"&nbsp;|&nbsp; Capital: ${p.get('capital', 0):,.0f} &nbsp;|&nbsp; Rebalanceo: {p.get('rebalanceo','')}",
        ss["Normal"]))
    S.append(Spacer(1, 8))

    # ─── Comparación de métodos ───
    comp = datos.get("comparacion", {})
    if comp:
        S.append(Paragraph("1. Comparación de métodos", ss["H2"]))
        S.append(Paragraph(f"<b>Método recomendado (mayor Sharpe):</b> "
                           f"<font color='#800000'>{comp.get('ranking', {}).get('ganador','')}</font>", ss["Normal"]))
        S.append(Spacer(1, 4))
        filas = [["Método", "Riqueza final", "Ret. anual", "Volatilidad", "Sharpe", "Máx. DD"]]
        for m in comp.get("metodos", []):
            mt = m["metricas"]
            filas.append([m["nombre"], f"${mt['riqueza_final']:,.0f}", f"{mt['retorno_anual']*100:.1f}%",
                          f"{mt['volatilidad']*100:.1f}%", f"{mt['sharpe']:.3f}", f"{mt['max_drawdown']*100:.1f}%"])
        S.append(_tabla(filas, anchos=[5.2 * cm, 2.7 * cm, 2.2 * cm, 2.2 * cm, 1.8 * cm, 2.1 * cm]))
        S.append(Spacer(1, 10))

    # ─── Backtesting ───
    bt = datos.get("backtest", {})
    if bt:
        S.append(Paragraph("2. Backtesting out-of-sample", ss["H2"]))
        S.append(Paragraph(
            f"Optimización con datos hasta <b>{bt.get('fecha_corte','')}</b> "
            f"({int(bt.get('fraccion_train', 0.7)*100)}% entrenamiento) y evaluación en el periodo posterior no visto.",
            ss["Normal"]))
        S.append(Spacer(1, 4))
        ins, out = bt.get("in_sample", {}), bt.get("out_sample", {})
        filas = [["Métrica", "In-sample", "Out-of-sample"],
                 ["Retorno anual", f"{ins.get('retorno_anual',0)*100:.1f}%", f"{out.get('retorno_anual',0)*100:.1f}%"],
                 ["Volatilidad", f"{ins.get('volatilidad',0)*100:.1f}%", f"{out.get('volatilidad',0)*100:.1f}%"],
                 ["Sharpe", f"{ins.get('sharpe',0):.3f}", f"{out.get('sharpe',0):.3f}"],
                 ["VaR 95%", f"{ins.get('var_95',0)*100:.2f}%", f"{out.get('var_95',0)*100:.2f}%"],
                 ["CVaR 95%", f"{ins.get('cvar_95',0)*100:.2f}%", f"{out.get('cvar_95',0)*100:.2f}%"],
                 ["Máx. drawdown", f"{ins.get('max_drawdown',0)*100:.1f}%", f"{out.get('max_drawdown',0)*100:.1f}%"]]
        S.append(_tabla(filas, anchos=[5 * cm, 4 * cm, 4 * cm]))
        S.append(Spacer(1, 6))
        pesos = bt.get("pesos", {})
        top = ", ".join(f"{t} {w*100:.0f}%" for t, w in sorted(pesos.items(), key=lambda kv: kv[1], reverse=True) if w > 0.01)
        S.append(Paragraph(f"<b>Portafolio óptimo (in-sample):</b> {top}", ss["Normal"]))
        S.append(Spacer(1, 12))

    S.append(Paragraph(f"<i>{DISCLAIMER}</i>", ss["Nota"]))
    S.append(Paragraph("Generado por Ernesto Investing AI · Curso ADA · UNMSM-FISI", ss["Nota"]))

    doc.build(S)
    buf.seek(0)
    return buf.getvalue()
