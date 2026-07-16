# Guion del video de sustentación — Ernesto Investing AI

**Requisitos:** ≥720p (ideal 1080p), duración mínima 30 min (un video) o 40 min (varios),
**alternancia obligatoria PPT ↔ demo ↔ código**, publicado en YouTube con la descripción del template.

## Estructura sugerida (≈35 min)

| Bloque | Tiempo | Modo | Contenido |
|--------|--------|------|-----------|
| 1. Presentación | 0:00–3:00 | PPT | Portada, equipo, objetivos y conexión con ADA (slides 1–2). |
| 2. Marco teórico | 3:00–8:00 | PPT + código | Markowitz, NSGA-II, DP y extra (slide 3) mostrando `portfolio_core/markowitz.py`, `nsga2.py`, `dp.py`. |
| 3. Arquitectura | 8:00–12:00 | PPT + código | Diagrama de componentes (slide 4) + recorrido por `backend/main.py` y `portfolio_core/`. |
| 4. Demo Módulo 1 | 12:00–16:00 | Demo | Cargar datos, frontera eficiente, máx. Sharpe, riqueza y export Excel. |
| 5. Demo Módulo 2 | 16:00–20:00 | Demo + código | NSGA-II: frente de Pareto **animado**; mostrar `optimizar_nsga2`. |
| 6. Demo Módulo 3 | 20:00–23:00 | Demo | DP: tabla de Bellman animada, 3 estrategias, timeline. |
| 7. Demo Módulo 4 | 23:00–26:00 | Demo | Comparación cruzada, ranking y export multi-hoja. |
| 8. Valor agregado | 26:00–32:00 | Demo + código | **Paso a paso (SSE)**, análisis de complejidad, asesor IA (Gemini) y backtesting + PDF. Mostrar `tracing.py` y `stream.py`. |
| 9. Resultados y conclusiones | 32:00–35:00 | PPT | Ranking (DP gana), deterioro out-of-sample, conclusiones (slides 5–7). |

## Consejos
- Tener el backend (`uvicorn`) y el frontend (`npm run dev`) corriendo antes de grabar.
- Usar `USE_LIVE_DATA=false` para una demo reproducible; mencionar que con `true` usa datos reales de Yahoo Finance.
- Al mostrar el paso a paso, elegir velocidad "medio" para que se aprecie la ejecución.
- Cada integrante debe intervenir (repartir bloques) y aparecer en la sección de lecciones aprendidas.

## Descripción de YouTube (copiar y adaptar)
Ver `docs/credenciales_template.txt` (sección "Descripción de YouTube / README").
