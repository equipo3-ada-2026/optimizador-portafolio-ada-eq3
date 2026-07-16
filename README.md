# Ernesto Investing AI 📈

**Sistema Web de Optimización de Portafolio de Inversión Bursátil usando Inteligencia Artificial**

Proyecto Final del curso **Análisis y Diseño de Algoritmos (ADA)** — Universidad Nacional Mayor de San Marcos (UNMSM), Facultad de Ingeniería de Sistemas e Informática (FISI), Escuela de Ingeniería de Software. Ciclo **2026-II**.

Integra dos temas centrales del curso — **Algoritmos Genéticos (NSGA-II)** y **Programación Dinámica (Bellman)** — aplicados a la optimización de un portafolio de 5 acciones mineras con operaciones en Perú (`FSM`, `VOLCABC1.LM`, `ABX.TO`, `BVN`, `BHP`), con datos de Yahoo Finance (2015–2024) y capital de $100,000.

> ⚠️ Los datos y resultados son simulaciones con fines académicos y **no constituyen asesoría de inversión**.

---

## 🏗️ Arquitectura

Motor de algoritmos en Python (`portfolio_core`) expuesto vía **FastAPI** y consumido por un frontend **React**. Todo el entregable vive en este único repositorio.

```
portfolio_core/   Motor puro y testeable: Markowitz, NSGA-II, DP, métricas, persistencia
backend/          API REST (FastAPI) que expone el motor
frontend/         SPA React + Vite + TypeScript (Plotly.js / Chart.js)
notebooks/        Notebooks de los 4 módulos (Google Colab)
tests/            Pruebas unitarias (pytest)
data_cache/       Dataset offline reproducible (sin necesidad de internet)
docs/             Informe, PPT, diagramas UML (PlantUML), guion de video
```

### Módulos del sistema
| Módulo | Tema ADA | Contenido |
|--------|----------|-----------|
| **1 · Datos y Markowitz** | Media-Varianza | Frontera eficiente, máx. Sharpe y mín. varianza (SLSQP) |
| **2 · NSGA-II** | Algoritmos Genéticos | Optimización bi-objetivo, frente de Pareto, hypervolume/IGD |
| **3 · Prog. Dinámica** | Programación Dinámica | Rebalanceo de Bellman con costos de transacción |
| **4 · Comparación** | Integración | GA vs DP vs Markowitz vs Buy&Hold + ranking |

### Valor agregado (diferenciadores)
- 🧬 **Visualización animada** del proceso de los algoritmos (evolución del Pareto, llenado de la tabla DP).
- ⏱️ **Análisis de complejidad empírica** (tiempo de ejecución vs. tamaño del problema).
- 🤖 **Asesor IA** que interpreta los resultados en lenguaje natural.
- 📄 **Reporte PDF** y **backtesting** out-of-sample (VaR/CVaR/drawdown).

---

## 🚀 Ejecución local

### Requisitos
- Python 3.10+ · Node.js 18+

### Backend (FastAPI)
```bash
python -m venv .venv
.venv/Scripts/activate          # Windows  (source .venv/bin/activate en Linux/Mac)
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
# API en http://localhost:8000  ·  docs interactivos en http://localhost:8000/docs
```

### Frontend (React)
```bash
cd frontend
npm install
npm run dev
# App en http://localhost:5173  (proxy /api -> backend :8000)
```

### Tests
```bash
pytest
```

### Configuración
Copiar `.env.example` a `.env`. Todo es opcional:
- `USE_LIVE_DATA=true` para descargar datos reales de Yahoo Finance (por defecto usa el dataset offline reproducible).
- `GEMINI_API_KEY` para el Asesor IA con Google Gemini (sin clave usa un fallback determinista).
- `MONGODB_URI` para persistir corridas en MongoDB Atlas (sin URI usa un JSON local).

---

## 👥 Equipo

Curso: Análisis y Diseño de Algoritmos — FISI — UNMSM · Ciclo 2026-II
Docente líder del proyecto: Prof. Mg. Ing. Ernesto D. Cancho-Rodríguez, MBA — The George Washington University.

_(Completar con los integrantes del equipo y las URLs del sistema desplegado.)_
