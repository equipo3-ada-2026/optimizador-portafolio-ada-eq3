# Guion del video — Ernesto Investing AI (Equipo 3)

**Formato exigido por las directivas:** ≥ **720p** (ideal 1080p), duración **mínima 30 min** (un solo video),
**alternancia obligatoria PPT ↔ demo ↔ código**, publicado en YouTube con descripción completa y su URL en la
Google Sheet del curso.

> Este guion está pensado para que lo grabe **una sola persona**. Duración objetivo: **~36 minutos** (con holgura
> sobre el mínimo de 30). Los tiempos son referenciales; habla con naturalidad.

---

## 0. Preparativos ANTES de grabar (checklist)
- [ ] **Despertar el backend** (plan Free duerme): abre `https://optimizador-portafolio-ada-eq3-api.onrender.com/api/health` y espera `{"status":"ok"}` (~50 s la 1ª vez).
- [ ] Abrir en pestañas/ventanas listas para alternar:
  - Navegador 1 → la **app**: `https://optimizador-portafolio-ada-eq3.vercel.app`
  - Navegador 2 → **API docs**: `…onrender.com/docs` · **MongoDB Atlas** (Browse Collections) · **repo GitHub**
  - **PowerPoint** en pantalla completa: `docs/Presentacion_Proyecto_W14.pptx`
  - **VS Code** abierto en la carpeta del proyecto (para mostrar código)
- [ ] Grabador de pantalla (OBS Studio o Xbox Game Bar) a **1080p**, con **micrófono** probado.
- [ ] (Opcional) Correr el sistema en **local** por si el free tier va lento: `powershell -File run.ps1`.
- [ ] Silenciar notificaciones. Tener agua a mano 🙂.

---

## 1. Presentación e introducción — **[PPT]** · 0:00 – 2:30
**En pantalla:** portada de la PPT.
**Guion:**
> "Hola, soy [nombre], del **Equipo 3** del curso Análisis y Diseño de Algoritmos de la UNMSM. Presento nuestro
> proyecto final: **Ernesto Investing AI**, un sistema web de optimización de portafolio de inversión que integra
> **algoritmos genéticos** y **programación dinámica**. En este video recorreré la teoría, la arquitectura, una
> demostración en vivo del sistema desplegado, el código de los algoritmos, los resultados y las pruebas."

Avanza a la slide de **objetivos**:
> "El objetivo es optimizar un portafolio de 5 acciones mineras con operaciones en Perú, entre 2015 y 2024, con
> un capital de 100 000 dólares, y sobre todo **mostrar cómo trabajan los algoritmos por dentro**."

## 2. Marco teórico — **[PPT ↔ código]** · 2:30 – 6:30
**En pantalla:** slides "Algoritmos implementados" y "Métricas".
**Guion (PPT):**
> "Usamos cuatro enfoques: **Markowitz** (media-varianza, resuelto con SLSQP), el genético **NSGA-II** que da el
> frente de Pareto retorno–riesgo, la **programación dinámica** de Bellman para el rebalanceo multiperiodo con
> costos de transacción, y algoritmos complementarios: Risk Parity, Branch & Bound y Simulated Annealing."

**Cambia a VS Code (código):** abre `portfolio_core/` y muestra la estructura.
> "Todo el motor vive en `portfolio_core`, una librería Python pura y testeable — la **única fuente de verdad**,
> reutilizada por el backend y por los notebooks. Aquí está `markowitz.py`, `nsga2.py`, `dp.py`, `extra.py`…"

Muestra brevemente la firma de `markowitz.optimizar` y la fórmula de Bellman en `dp.py` (comentario de cabecera).

## 3. Arquitectura del sistema — **[PPT ↔ código]** · 6:30 – 9:30
**En pantalla:** slide del **diagrama de componentes (UML)**.
**Guion:**
> "La arquitectura es full-stack: **React** en el frontend, **FastAPI** en el backend con REST y Server-Sent
> Events, el motor en Python, **MongoDB Atlas** para persistencia y **Google Gemini** para el asesor. Optamos por
> React + FastAPI en lugar de Streamlit, opción avalada por las indicaciones adicionales."

**Cambia a VS Code:** abre `backend/main.py`.
> "El backend registra los routers de cada módulo y expone el motor. Cada endpoint está tipado con Pydantic, por
> eso la documentación en `/docs` es automática."

Muestra rápido `backend/routers/` y menciona la carga tolerante de routers.

## 4. Demo — Módulo 1: Datos y Markowitz — **[demo ↔ código]** · 9:30 – 14:00
**En pantalla:** la **app desplegada** → Módulo 1.
**Guion (demo):**
> "Entro al sistema desplegado en Vercel. Arriba está el **panel de datos** (5 tickers, 2015–2024, 100 000 USD).
> Pulso **Cargar Datos**: se descargan/preparan los precios y veo la tabla de calidad y la matriz de correlación.
> Ahora **Ejecutar Optimizador**: aparece la **frontera eficiente**, el portafolio de **máximo Sharpe** (la
> estrella), la composición óptima y la **simulación de riqueza** Buy&Hold vs. Markowitz. Puedo **exportar a Excel**."

Pasa el cursor por un ícono ⓘ para mostrar los tooltips.
**Cambia a VS Code (código):** abre `portfolio_core/markowitz.py`.
> "Por dentro, `optimizar` resuelve con SLSQP la mínima varianza para cada retorno objetivo y arma la frontera;
> aquí están las restricciones: los pesos suman 1 y son no negativos."

## 5. Demo — Módulo 2: NSGA-II — **[demo ↔ código]** · 14:00 – 18:30
**En pantalla:** app → Módulo 2 → **Ejecutar NSGA-II**.
**Guion (demo):**
> "Ejecuto el algoritmo genético. Miren cómo el **frente de Pareto se anima generación a generación** (uso el
> botón de reproducir). Cada punto es un portafolio no dominado, coloreado por su Sharpe. Abajo, la **convergencia**:
> el hypervolume sube y el IGD baja. Y extrae 3 portafolios: conservador, agresivo y de máximo Sharpe."

**Cambia a VS Code:** `portfolio_core/nsga2.py`.
> "Usamos DEAP: selección por no-dominancia y crowding distance, cruce SBX y mutación polinomial. Guardamos un
> **snapshot por generación** para poder animar el frente en el frontend."

## 6. Demo — Módulo 3: Programación Dinámica — **[demo ↔ código]** · 18:30 – 22:00
**En pantalla:** app → Módulo 3 → **Ejecutar DP**.
**Guion (demo):**
> "Aquí resolvemos Bellman por **inducción hacia atrás**: se ve cómo se **llena la tabla DP** (del último periodo
> al primero). La política decide, en cada periodo, cuánto asignar al portafolio riesgoso considerando el costo
> de transacción. Comparo 3 estrategias: Buy&Hold, DP Optimizado y Siempre Rebalancear — y la DP gana."

**Cambia a VS Code:** `portfolio_core/dp.py` (muestra la recurrencia de Bellman en el docstring).

## 7. Demo — Módulo 4: Comparación cruzada — **[demo]** · 22:00 – 24:30
**En pantalla:** app → Módulo 4 → **Ejecutar comparación**.
**Guion:**
> "Este módulo integra todos los métodos sobre la misma trayectoria: curvas de riqueza superpuestas, barras de
> métricas y un **ranking automático**. El ganador por Sharpe es la **Programación Dinámica**. Todo se exporta a
> Excel con una hoja por método."

## 8. Valor agregado — **[demo ↔ código]** · 24:30 – 30:30
**Ejecución paso a paso (SSE)** — app → **Ejecución paso a paso**:
> "Este es nuestro diferenciador: elijo un algoritmo y veo **en vivo cómo se ejecuta el código** — la línea
> resaltada, una **consola** de salida y el **estado** parcial. Es literalmente ver el algoritmo trabajando."

Muestra brevemente `portfolio_core/tracing.py` y `backend/routers/stream.py` (SSE).

**Análisis de complejidad** — app → **Análisis de Complejidad** → Ejecutar benchmark:
> "Medimos el tiempo real vs. el tamaño y ajustamos el **Big-O empírico**, contrastado con el teórico: Markowitz
> y NSGA-II lineales, la recurrencia de Bellman cuadrática, Branch & Bound polinómico por la cardinalidad."

**Asesor IA (Gemini)** — app → **Asesor IA** → Analizar / pregunta:
> "Un asesor con **Google Gemini** interpreta los resultados en lenguaje natural y responde consultas."

**Backtesting + PDF** — app → **Backtesting & PDF**:
> "Y un **backtesting out-of-sample**: optimizamos con datos pasados y evaluamos en datos no vistos; el Sharpe
> cae fuera de muestra, como es esperable. Genero también un **reporte PDF**."

## 9. Resultados, pruebas y despliegue — **[PPT ↔ demo]** · 30:30 – 34:00
**En pantalla:** slide de **resultados** (tabla de ranking) y slide de **casos de prueba** (captura pytest).
> "En resumen: los métodos de optimización superan al Buy&Hold, y la DP logra el mejor desempeño ajustado por
> riesgo. El motor está validado con **19 pruebas unitarias** (pytest) en integración continua."

**Cambia a navegador (demo de despliegue):**
> "El sistema está **desplegado en producción**: el frontend en **Vercel**, la API en **Render** (muestro
> `/docs`), y la persistencia en **MongoDB Atlas** — aquí en el **Historial** se ven las corridas guardadas en la
> nube. Todo el código está en el repositorio público de GitHub."

## 10. Conclusiones y cierre — **[PPT]** · 34:00 – 36:00
**En pantalla:** slide de conclusiones.
> "Como conclusión: integramos genéticos y programación dinámica en un sistema web real, desplegado y probado, con
> un fuerte componente **didáctico** — el objetivo de un curso de *análisis y diseño* de algoritmos. Gracias por
> ver este video. Los enlaces están en la descripción."

---

## Descripción de YouTube (copiar y pegar)
```
Curso: Análisis y Diseño de Algoritmos - FISI - UNMSM
Ciclo: 2026-II
Docente Líder del Proyecto: Prof. Mg. Ing. Ernesto D. Cancho-Rodríguez, MBA — The George Washington University (ecr@gwu.edu)

Proyecto: Ernesto Investing AI
Sistema Web de Optimización de Portafolio de Inversión Bursátil usando Inteligencia Artificial

Equipo: Equipo 3 (UNMSM)
Integrantes:
  Arboleda Sánchez, Ericka Sofía · Bernilla Sánchez, Juan Diego · Cerna Sifuentes, Augusto Nicolás
  López Padilla, Enzo Fabrizio · Rodríguez Pérez, Santiago de Jesús · Anselmo Albornoz, Félix Moroni
  Goitia Peves, Angelo Diego · Grijalva De La Cruz, Rony Smith · Huamanchahua Huayanay, Óscar
  Luera Collazos, Jeremy Alessandro · Vargas Chota, Piero Carlinho

ENLACES:
  Sistema Web: https://optimizador-portafolio-ada-eq3.vercel.app
  API (backend): https://optimizador-portafolio-ada-eq3-api.onrender.com
  Repositorio GitHub: https://github.com/equipo3-ada-2026/optimizador-portafolio-ada-eq3

HERRAMIENTAS UTILIZADAS:
  Python · Google Colab · FastAPI · MongoDB Atlas · React · Vite · yfinance · Plotly.js · Google Gemini · GitHub · Render · Vercel
```

## Consejos finales
- Habla pausado; si te trabas, **no cortes** — puedes editar después.
- Si el free tier de Render va lento en la demo, cambia a **local** (`run.ps1`) sin decirlo; la app se ve igual.
- Verifica al final que el video dure **≥ 30 min** y esté en **1080p** antes de subirlo.
- Sube a YouTube (puede ser "no listado"), pega la descripción de arriba y **registra la URL en la Google Sheet**.
