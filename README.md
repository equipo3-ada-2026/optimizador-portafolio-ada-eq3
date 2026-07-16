# Ernesto Investing AI 📈

**Sistema Web de Optimización de Portafolio de Inversión Bursátil usando Inteligencia Artificial**

📦 Repositorio: https://github.com/equipo3-ada-2026/optimizador-portafolio-ada-eq3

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

![Diagrama de componentes](docs/img/componentes.png)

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

### Inicio rápido con Docker (un comando)
```bash
docker compose up --build
# Frontend: http://localhost:8080  ·  API: http://localhost:8000/docs
```
O sin Docker, un solo comando: `powershell -File run.ps1` (Windows) · `bash run.sh` (Linux/Mac).
Guía completa de despliegue en la nube: [docs/DESPLIEGUE.md](docs/DESPLIEGUE.md).

### Requisitos (modo manual)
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

## ☁️ Despliegue

- **Backend (FastAPI):** Render — `render.yaml` / `Dockerfile` / `Procfile` incluidos. Start: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`.
- **Frontend (React):** Vercel (`frontend/vercel.json`) o **GitHub Pages** (workflow `.github/workflows/deploy-pages.yml`). Definir la variable `VITE_API_URL` con la URL del backend.
- **Base de datos:** MongoDB Atlas (o almacén JSON local si no se configura `MONGODB_URI`).
- **CI:** `.github/workflows/ci.yml` corre `pytest` y el build del frontend.

| Recurso | URL |
|---------|-----|
| Repositorio | https://github.com/equipo3-ada-2026/optimizador-portafolio-ada-eq3 |
| **Sistema web (frontend)** | **https://optimizador-portafolio-ada-eq3.vercel.app** |
| API (backend) | https://optimizador-portafolio-ada-eq3-api.onrender.com |
| API — documentación | https://optimizador-portafolio-ada-eq3-api.onrender.com/docs |
| Video YouTube | _[por completar]_ |

## 👥 Equipo

Curso: **Análisis y Diseño de Algoritmos** — FISI — UNMSM · Ciclo 2026-II
Docente líder del proyecto: **Prof. Mg. Ing. Ernesto D. Cancho-Rodríguez, MBA** — The George Washington University.

**Integrantes (UNMSM):**

| Apellidos y Nombres | Código |
|---------------------|--------|
| Arboleda Sánchez, Ericka Sofía | 24200047 |
| Bernilla Sánchez, Juan Diego | 24200049 |
| Cerna Sifuentes, Augusto Nicolás | 24200053 |
| López Padilla, Enzo Fabrizio | 24200165 |
| Rodríguez Pérez, Santiago de Jesús | 24200064 |
| Anselmo Albornoz, Félix Moroni | 24200183 |
| Goitia Peves, Angelo Diego | 24200184 |
| Grijalva De La Cruz, Rony Smith | 24200058 |
| Huamanchahua Huayanay, Óscar | 24200161 |
| Luera Collazos, Jeremy Alessandro | 24200185 |
| Vargas Chota, Piero Carlinho | 24200085 |

### Herramientas utilizadas
[Python](https://www.python.org/) · [Google Colab](https://colab.research.google.com/) · [FastAPI](https://fastapi.tiangolo.com/) · [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) · [React](https://react.dev/) · [Vite](https://vitejs.dev/) · [yfinance](https://pypi.org/project/yfinance/) · [Plotly.js](https://plotly.com/javascript/) · [Chart.js](https://www.chartjs.org/) · [Google Gemini](https://ai.google.dev/) · [GitHub](https://github.com/) · [Render](https://render.com/) · [ngrok](https://ngrok.com/)
