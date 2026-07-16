# Código explicado — función por función

Documentación de referencia del código Python (backend/motor, extraído automáticamente con `ast`) y de los módulos clave del frontend (TypeScript/React).

## Backend y motor (Python)

### `portfolio_core/advisor.py`

*portfolio_core.advisor — Asesor de inversión con IA (Google Gemini)*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_resumen_contexto` | `_resumen_contexto(contexto: dict) -> str` | — |
| `_gemini` | `_gemini(prompt: str) -> str | None` | — |
| `_interpretar_sharpe` | `_interpretar_sharpe(s: float) -> str` | — |
| `_plantilla` | `_plantilla(contexto: dict, pregunta: str) -> str` | — |
| `asesorar` | `asesorar(contexto: dict, pregunta: str='') -> dict` | — |

### `portfolio_core/backtest.py`

*portfolio_core.backtest — Backtesting out-of-sample*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `backtest_out_of_sample` | `backtest_out_of_sample(precios: pd.DataFrame, tickers, fraccion_train: float=0.7, rebalanceo: str='Mensual', capital: float=CAPITAL_INICIAL, costo_transaccion: float=0.001, rf: float=TASA_LIBRE_RIESGO) -> dict` | — |

### `portfolio_core/compare.py`

*portfolio_core.compare — Módulo 4: comparación cruzada de métodos*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `comparar_metodos` | `comparar_metodos(precios: pd.DataFrame, mu, sigma, tickers, rebalanceo: str='Mensual', capital: float=CAPITAL_INICIAL, poblacion: int=80, generaciones: int=60, costo_transaccion: float=0.001, horizonte: int=12, paso_grilla: float=0.1, incluir_extra: bool=True, rf: float=TASA_LIBRE_RIESGO) -> dict` | — |

### `portfolio_core/complexity.py`

*portfolio_core.complexity — Análisis de complejidad empírica*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_medir` | `_medir(fn) -> float` | — |
| `_sigma_sintetica` | `_sigma_sintetica(n: int, semilla: int=3)` | Matriz de covarianza SPD y vector de retornos sintéticos de tamaño n. |
| `_nucleo_bellman` | `_nucleo_bellman(S: int, T: int=24) -> None` | Núcleo aislado de la inducción hacia atrás de Bellman con S estados y T periodos. |
| `_ajustar_complejidad` | `_ajustar_complejidad(x, y, permitir_exp: bool=True) -> dict` | Ajusta potencia (log-log) y —si 'permitir_exp'— exponencial (semi-log), y |
| `analisis_completo` | `analisis_completo(precios, mu, sigma, tickers) -> dict` | — |

### `portfolio_core/config.py`

*portfolio_core.config — Configuración global compartida del sistema*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `nombre_corto` | `nombre_corto(ticker: str) -> str` | Devuelve el nombre corto legible del ticker, o el propio ticker si no hay metadato. |

### `portfolio_core/data.py`

*portfolio_core.data — Carga, limpieza y estadísticos de datos de mercado*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_descargar_yahoo` | `_descargar_yahoo(tickers: list[str], inicio: str, fin: str) -> pd.DataFrame` | Descarga precios de cierre de Yahoo Finance. Devuelve DataFrame (Fecha x tickers). |
| `generar_precios_sinteticos` | `generar_precios_sinteticos(tickers: list[str] | None=None, inicio: str=FECHA_INICIO, fin: str=FECHA_FIN, semilla: int=2026) -> pd.DataFrame` | Genera series de precios sintéticas correlacionadas (movimiento browniano |
| `asegurar_dataset_offline` | `asegurar_dataset_offline() -> pd.DataFrame` | Devuelve el dataset offline; lo genera y persiste (parquet) si no existe. |
| `limpiar_precios` | `limpiar_precios(precios: pd.DataFrame) -> pd.DataFrame` | Elimina duplicados de fecha, precios no positivos y faltantes; ordena por fecha. |
| `reporte_calidad` | `reporte_calidad(precios: pd.DataFrame) -> dict` | Resumen de calidad/estadísticos por activo, para mostrar en la UI. |
| `cargar_precios` | `cargar_precios(tickers: list[str] | None=None, inicio: str=FECHA_INICIO, fin: str=FECHA_FIN, use_live: bool | None=None) -> pd.DataFrame` | Carga precios de cierre limpios (DataFrame Fecha x tickers). |
| `retornos_log` | `retornos_log(precios: pd.DataFrame) -> pd.DataFrame` | Retornos logarítmicos diarios. |
| `estadisticas_anualizadas` | `estadisticas_anualizadas(retornos: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]` | Devuelve (mu, sigma): |
| `preparar_datos` | `preparar_datos(tickers: list[str] | None=None, inicio: str=FECHA_INICIO, fin: str=FECHA_FIN, use_live: bool | None=None) -> dict` | Pipeline completo: carga -> limpia -> retornos -> (mu, sigma) + reporte. |
| `proveniencia` | `proveniencia(precios: pd.DataFrame, use_live: bool) -> dict` | Metadatos de procedencia de los datos (para trazabilidad y persistencia). |

### `portfolio_core/dp.py`

*portfolio_core.dp — Rebalanceo multiperiodo por Programación Dinámica (Bellman)*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_segmentos` | `_segmentos(n_filas: int, horizonte: int) -> list[np.ndarray]` | Divide los índices de días en 'horizonte' periodos contiguos. |
| `_simular_secuencia` | `_simular_secuencia(P: np.ndarray, segs: list[np.ndarray], pesos_seq: list[np.ndarray], capital: float, lam: float, rebalancear: bool)` | Simula la riqueza diaria siguiendo una secuencia de pesos objetivo por periodo. |
| `_metricas_serie` | `_metricas_serie(serie: list[float], capital: float) -> dict` | — |
| `optimizar_dp` | `optimizar_dp(precios: pd.DataFrame, mu, sigma, tickers, horizonte: int=12, costo_transaccion: float=0.001, paso_grilla: float=0.1, capital: float=CAPITAL_INICIAL, rf: float=TASA_LIBRE_RIESGO) -> dict` | — |

### `portfolio_core/extra.py`

*portfolio_core.extra — Algoritmos complementarios (valor agregado)*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `risk_parity` | `risk_parity(sigma, iteraciones: int=800) -> np.ndarray` | Pesos de paridad de riesgo por iteración de punto fijo (long-only, Σw=1). |
| `_sharpe_subconjunto` | `_sharpe_subconjunto(indices, mu, sigma, rf) -> tuple[float, np.ndarray]` | Máximo Sharpe usando solo los activos de 'indices' (resto peso 0). |
| `branch_and_bound_cardinalidad` | `branch_and_bound_cardinalidad(mu, sigma, tickers, K: int=3, rf: float=TASA_LIBRE_RIESGO) -> dict` | Selecciona a lo más K activos maximizando el Sharpe, explorando el árbol de |
| `simulated_annealing` | `simulated_annealing(mu, sigma, tickers, t0: float=1.0, t_min: float=0.001, alpha: float=0.95, iters_por_temp: int=30, semilla: int=7, rf: float=TASA_LIBRE_RIESGO) -> dict` | Optimiza los pesos (máx. Sharpe) con recocido simulado. Registra la traza. |

### `portfolio_core/markowitz.py`

*portfolio_core.markowitz — Optimización media-varianza (Markowitz, 1952)*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_restricciones_base` | `_restricciones_base(n: int)` | Restricción de presupuesto Σw = 1 y límites long-only. |
| `minima_varianza` | `minima_varianza(mu: np.ndarray, sigma: np.ndarray) -> np.ndarray` | Portafolio de mínima varianza global. |
| `maximo_sharpe` | `maximo_sharpe(mu: np.ndarray, sigma: np.ndarray, rf: float=TASA_LIBRE_RIESGO) -> np.ndarray` | Portafolio tangente (máximo ratio de Sharpe). |
| `_min_var_para_retorno` | `_min_var_para_retorno(mu: np.ndarray, sigma: np.ndarray, retorno_objetivo: float) -> np.ndarray` | Mínima varianza sujeta a un retorno objetivo (un punto de la frontera). |
| `frontera_eficiente` | `frontera_eficiente(mu: np.ndarray, sigma: np.ndarray, n_puntos: int=FRONTERA_N_PUNTOS) -> dict` | Construye la frontera eficiente barriendo retornos objetivo entre el retorno |
| `puntos_individuales` | `puntos_individuales(mu: np.ndarray, sigma: np.ndarray) -> dict` | Retorno y volatilidad de cada activo individual (para el scatter). |
| `optimizar` | `optimizar(mu: np.ndarray, sigma: np.ndarray, tickers: list[str], rf: float=TASA_LIBRE_RIESGO, n_puntos: int=FRONTERA_N_PUNTOS) -> dict` | Resultado completo del Módulo 1 (Markowitz), serializable: |

### `portfolio_core/metrics.py`

*portfolio_core.metrics — Métricas de riesgo/retorno y simulación de riqueza*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `retorno_esperado` | `retorno_esperado(pesos: np.ndarray, mu: np.ndarray) -> float` | Retorno anual esperado del portafolio: wᵀ·μ. |
| `volatilidad` | `volatilidad(pesos: np.ndarray, sigma: np.ndarray) -> float` | Volatilidad (desviación estándar) anual del portafolio: √(wᵀ·Σ·w). |
| `sharpe_ratio` | `sharpe_ratio(pesos: np.ndarray, mu: np.ndarray, sigma: np.ndarray, rf: float=TASA_LIBRE_RIESGO) -> float` | Ratio de Sharpe: (retorno − rf) / volatilidad. |
| `retornos_portafolio` | `retornos_portafolio(pesos: np.ndarray, retornos: pd.DataFrame) -> pd.Series` | Serie temporal de retornos diarios del portafolio dado un vector de pesos. |
| `sortino_ratio` | `sortino_ratio(pesos: np.ndarray, retornos: pd.DataFrame, rf: float=TASA_LIBRE_RIESGO) -> float` | Ratio de Sortino: penaliza solo la volatilidad a la baja (downside deviation). |
| `max_drawdown` | `max_drawdown(riqueza: np.ndarray | pd.Series) -> float` | Máxima caída pico-a-valle (valor negativo o cero), como fracción. |
| `valor_en_riesgo` | `valor_en_riesgo(retornos_diarios: np.ndarray | pd.Series, nivel: float=0.95) -> float` | VaR histórico (positivo = pérdida potencial) al nivel de confianza dado. |
| `cvar` | `cvar(retornos_diarios: np.ndarray | pd.Series, nivel: float=0.95) -> float` | CVaR / Expected Shortfall: pérdida media en la cola peor (1−nivel). |
| `simular_buy_and_hold` | `simular_buy_and_hold(pesos: np.ndarray, precios: pd.DataFrame, capital: float=CAPITAL_INICIAL) -> pd.Series` | Buy & Hold: compra inicial según 'pesos' y se mantiene. La riqueza evoluciona |
| `simular_rebalanceo` | `simular_rebalanceo(pesos: np.ndarray, precios: pd.DataFrame, frecuencia: str='Mensual', capital: float=CAPITAL_INICIAL, costo_transaccion: float=0.0) -> pd.Series` | Estrategia rebalanceada a pesos objetivo 'pesos' cada 'frecuencia'. |
| `resumen_portafolio` | `resumen_portafolio(pesos: np.ndarray, mu: np.ndarray, sigma: np.ndarray, retornos: pd.DataFrame, riqueza: pd.Series | None=None, rf: float=TASA_LIBRE_RIESGO) -> dict` | Dict con todas las métricas clave de un portafolio, listo para serializar. |
| `metricas_desde_riqueza` | `metricas_desde_riqueza(riqueza, capital: float=CAPITAL_INICIAL) -> dict` | Métricas calculadas directamente desde una serie de riqueza (para comparar |

### `portfolio_core/nsga2.py`

*portfolio_core.nsga2 — Algoritmo Genético multiobjetivo NSGA-II (DEAP)*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_normalizar` | `_normalizar(ind) -> np.ndarray` | Convierte los genes a pesos válidos (no negativos, suma 1). |
| `_objetivos` | `_objetivos(ind, mu, sigma)` | (retorno esperado, volatilidad) del individuo. |
| `_hipervolumen_2d` | `_hipervolumen_2d(puntos_vol_negret: list[tuple[float, float]], ref: tuple[float, float]) -> float` | Hypervolume 2D (minimización en ambos ejes: x=volatilidad, y=−retorno). |
| `_igd` | `_igd(frente_obtenido: list[tuple[float, float]], frente_ref: list[tuple[float, float]]) -> float` | Inverted Generational Distance: distancia media de la referencia al frente obtenido. |
| `_frente_no_dominado` | `_frente_no_dominado(poblacion, mu, sigma)` | Devuelve la lista de individuos del primer frente de Pareto. |
| `optimizar_nsga2` | `optimizar_nsga2(mu, sigma, tickers, poblacion: int=100, generaciones: int=80, prob_cruce: float=0.9, prob_mutacion: float=0.2, semilla: int=42, frente_referencia: list[tuple[float, float]] | None=None, max_frames: int=40, rf: float=TASA_LIBRE_RIESGO) -> dict` | Ejecuta NSGA-II y devuelve un dict serializable con el frente final, los 3 |

### `portfolio_core/persistence.py`

*portfolio_core.persistence — Historial de corridas (MongoDB Atlas + fallback)*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| **clase `Corrida`** | — | Documento tipado de una corrida de optimización (colección MongoDB 'runs'). |
| &nbsp;&nbsp;`Corrida.to_doc` | `to_doc(self) -> dict` | — |
| **clase `_JsonStore`** | — | Almacén JSON local (fallback sin MongoDB). |
| &nbsp;&nbsp;`_JsonStore.__init__` | `__init__(self, path: Path=RUNS_JSON)` | — |
| &nbsp;&nbsp;`_JsonStore._read` | `_read(self) -> list[dict]` | — |
| &nbsp;&nbsp;`_JsonStore._write` | `_write(self, items: list[dict]) -> None` | — |
| &nbsp;&nbsp;`_JsonStore.guardar` | `guardar(self, doc: dict) -> str` | — |
| &nbsp;&nbsp;`_JsonStore.listar` | `listar(self, limite: int=50) -> list[dict]` | — |
| &nbsp;&nbsp;`_JsonStore.obtener` | `obtener(self, run_id: str) -> dict | None` | — |
| **clase `_MongoStore`** | — | Almacén MongoDB Atlas. |
| &nbsp;&nbsp;`_MongoStore.__init__` | `__init__(self, uri: str, db_name: str)` | — |
| &nbsp;&nbsp;`_MongoStore.guardar` | `guardar(self, doc: dict) -> str` | — |
| &nbsp;&nbsp;`_MongoStore.listar` | `listar(self, limite: int=50) -> list[dict]` | — |
| &nbsp;&nbsp;`_MongoStore.obtener` | `obtener(self, run_id: str) -> dict | None` | — |
| `_get_store` | `_get_store()` | Selecciona el backend de persistencia según el entorno. |
| `guardar_corrida` | `guardar_corrida(modulo: str, parametros: dict, resultado: dict, resumen: dict | None=None, proveniencia: dict | None=None) -> str` | Persiste una corrida de optimización (documento tipado) y devuelve su id. |
| `listar_corridas` | `listar_corridas(limite: int=50) -> list[dict]` | Lista metadatos de corridas recientes (sin el resultado completo). |
| `obtener_corrida` | `obtener_corrida(run_id: str) -> dict | None` | Recupera una corrida completa por id. |

### `portfolio_core/report.py`

*portfolio_core.report — Generación de reporte PDF profesional (reportlab)*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_estilos` | `_estilos()` | — |
| `_tabla` | `_tabla(datos, anchos=None)` | — |
| `generar_pdf` | `generar_pdf(datos: dict) -> bytes` | — |

### `portfolio_core/schema_dict.py`

*portfolio_core.schema_dict — Diccionario de datos (MongoDB + JSON + mercado)*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_campo` | `_campo(nombre, tipo, descripcion, ejemplo='')` | — |
| `catalogo_empresas` | `catalogo_empresas() -> list[dict]` | Catálogo de empresas a partir de EMPRESAS_METADATA. |
| `diccionario` | `diccionario() -> dict` | Diccionario de datos completo (para la API y la página 'Modelo de Datos'). |
| `to_markdown` | `to_markdown() -> str` | Renderiza el diccionario a Markdown (para docs/diccionario_datos.md). |

### `portfolio_core/tracing.py`

*portfolio_core.tracing — Ejecución paso a paso de los algoritmos*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_rf` | `_rf()` | — |
| `pasos_markowitz` | `pasos_markowitz(mu, sigma, tickers, n: int=40)` | — |
| `pasos_nsga2` | `pasos_nsga2(mu, sigma, tickers, poblacion=80, generaciones=60, prob_cruce=0.9, prob_mutacion=0.2, frente_referencia=None)` | — |
| `pasos_dp` | `pasos_dp(precios, mu, sigma, tickers, horizonte=12, costo_transaccion=0.001, paso_grilla=0.1)` | — |
| `pasos_branch_and_bound` | `pasos_branch_and_bound(mu, sigma, tickers, K: int=3)` | — |
| `pasos_simulated_annealing` | `pasos_simulated_annealing(mu, sigma, tickers)` | — |

### `backend/engine.py`

*backend.engine — Puente cacheado entre el backend y portfolio_core*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_clave` | `_clave(tickers: list[str], inicio: str, fin: str, use_live: bool) -> str` | — |
| `obtener_datos` | `obtener_datos(tickers: list[str] | None, inicio: str, fin: str, use_live: bool=False) -> dict` | Devuelve el paquete preparado (precios, retornos, mu, sigma, reporte), cacheado. |
| `serie_a_json` | `serie_a_json(serie: pd.Series, cada: int=1) -> dict` | Convierte una Series temporal a {fechas: [...], valores: [...]}, con submuestreo opcional. |
| `submuestreo` | `submuestreo(n: int, objetivo: int=400) -> int` | Paso de submuestreo para no enviar más de ~'objetivo' puntos al frontend. |

### `backend/exporting.py`

*Utilidades de exportación a Excel (.xlsx) con openpyxl. Devuelven bytes listos*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `dataframes_a_excel` | `dataframes_a_excel(hojas: dict[str, pd.DataFrame]) -> bytes` | Serializa un dict {nombre_hoja: DataFrame} a un archivo .xlsx en memoria. |
| `pesos_a_df` | `pesos_a_df(pesos: dict[str, float], etiqueta: str='Peso') -> pd.DataFrame` | — |

### `backend/main.py`

*Ernesto Investing AI — API (FastAPI)*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `raiz` | `raiz() -> dict` | — |
| `health` | `health() -> dict` | — |
| `config` | `config() -> dict` | Configuración por defecto que consume el frontend al iniciar. |
| `_incluir` | `_incluir(nombre_modulo: str) -> None` | — |

### `backend/responses.py`

*Modelos Pydantic de RESPUESTA (contratos de salida de la API).*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| **clase `_Base`** | — | — |
| **clase `ConfigResp`** | — | — |
| **clase `DataLoadResp`** | — | — |
| **clase `MarkowitzResp`** | — | — |
| **clase `NSGA2Resp`** | — | — |
| **clase `DPResp`** | — | — |
| **clase `CompareResp`** | — | — |
| **clase `ComplexityResp`** | — | — |
| **clase `BacktestResp`** | — | — |
| **clase `AdvisorContextResp`** | — | — |
| **clase `AdvisorAnswerResp`** | — | — |
| **clase `RunsListResp`** | — | — |
| **clase `DiccionarioResp`** | — | — |
| **clase `CatalogoResp`** | — | — |

### `backend/routers/advisor.py`

*Router del ASESOR IA (Google Gemini con fallback).*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_construir_contexto` | `_construir_contexto(p: ParametrosBase) -> dict` | — |
| `contexto` | `contexto(p: ParametrosBase) -> dict` | — |
| `preguntar` | `preguntar(p: ParametrosAsesor) -> dict` | — |

### `backend/routers/compare.py`

*Router del MÓDULO 4 — Comparación cruzada de métodos.*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_resolver` | `_resolver(p: ParametrosComparacion) -> dict` | — |
| `ejecutar` | `ejecutar(p: ParametrosComparacion) -> dict` | — |
| `exportar` | `exportar(p: ParametrosComparacion)` | — |

### `backend/routers/complexity.py`

*Router de ANÁLISIS DE COMPLEJIDAD empírica (valor agregado).*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `analizar` | `analizar(p: ParametrosBase) -> dict` | — |

### `backend/routers/data.py`

*Router de DATOS (Módulo 1, parte 1): carga y reporte de calidad del mercado.*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `cargar_datos` | `cargar_datos(p: ParametrosBase) -> dict` | Descarga/carga precios y devuelve reporte de calidad + series de precios |
| `_matriz_correlacion` | `_matriz_correlacion(d: dict) -> dict` | — |

### `backend/routers/dp.py`

*Router del MÓDULO 3 — Programación Dinámica (rebalanceo de Bellman).*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_resolver` | `_resolver(p: ParametrosDP) -> dict` | — |
| `optimizar` | `optimizar(p: ParametrosDP) -> dict` | — |
| `exportar` | `exportar(p: ParametrosDP)` | — |

### `backend/routers/markowitz.py`

*Router de MARKOWITZ (Módulo 1, parte 2): frontera eficiente, portafolios óptimos,*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_resolver` | `_resolver(p: ParametrosMarkowitz) -> dict` | Corre Markowitz completo + simulación de riqueza para el portafolio máx Sharpe. |
| `optimizar` | `optimizar(p: ParametrosMarkowitz) -> dict` | — |
| `exportar` | `exportar(p: ParametrosMarkowitz)` | Genera un Excel con pesos óptimos, frontera y simulación de riqueza. |

### `backend/routers/nsga2.py`

*Router del MÓDULO 2 — NSGA-II (Algoritmo Genético multiobjetivo).*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_resolver` | `_resolver(p: ParametrosNSGA2) -> dict` | — |
| `optimizar` | `optimizar(p: ParametrosNSGA2) -> dict` | — |
| `exportar` | `exportar(p: ParametrosNSGA2)` | — |

### `backend/routers/report.py`

*Router de REPORTE PDF y BACKTESTING (valor agregado).*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `correr_backtest` | `correr_backtest(p: ParametrosMarkowitz) -> dict` | — |
| `reporte_pdf` | `reporte_pdf(p: ParametrosComparacion)` | — |

### `backend/routers/runs.py`

*Router de HISTORIAL: lista y recupera corridas guardadas (MongoDB Atlas o JSON local).*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `listar` | `listar(limite: int=50) -> dict` | — |
| `obtener` | `obtener(run_id: str) -> dict` | — |

### `backend/routers/schema.py`

*Router de MODELO DE DATOS: sirve el diccionario de datos y el catálogo de empresas.*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `diccionario` | `diccionario() -> dict` | Diccionario de datos completo (entidades, campos y catálogo de empresas). |
| `catalogo` | `catalogo() -> dict` | Catálogo del universo de activos (metadatos de las empresas). |

### `backend/routers/stream.py`

*Router de EJECUCIÓN PASO A PASO (SSE).*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| `_tickers` | `_tickers(t: str | None) -> list[str] | None` | — |
| `_sse` | `_sse(pasos, codigo: list[str], delay: float)` | Serializa los pasos a formato SSE con retardo entre ellos (efecto 'en vivo'). |
| `stream_markowitz` | `stream_markowitz(tickers: str | None=None, inicio: str=FECHA_INICIO, fin: str=FECHA_FIN, use_live: bool=False, n: int=40, velocidad: str='medio')` | — |
| `stream_nsga2` | `stream_nsga2(tickers: str | None=None, inicio: str=FECHA_INICIO, fin: str=FECHA_FIN, use_live: bool=False, poblacion: int=Query(80, ge=8, le=300), generaciones: int=Query(60, ge=10, le=200), prob_cruce: float=0.9, prob_mutacion: float=0.2, velocidad: str='medio')` | — |
| `stream_dp` | `stream_dp(tickers: str | None=None, inicio: str=FECHA_INICIO, fin: str=FECHA_FIN, use_live: bool=False, horizonte: int=Query(12, ge=4, le=52), costo_transaccion: float=0.001, paso_grilla: float=0.1, velocidad: str='medio')` | — |
| `stream_bb` | `stream_bb(tickers: str | None=None, inicio: str=FECHA_INICIO, fin: str=FECHA_FIN, use_live: bool=False, k: int=Query(3, ge=1, le=5), velocidad: str='medio')` | — |
| `stream_sa` | `stream_sa(tickers: str | None=None, inicio: str=FECHA_INICIO, fin: str=FECHA_FIN, use_live: bool=False, velocidad: str='medio')` | — |

### `backend/schemas.py`

*Modelos Pydantic (contratos de la API). Compartidos por routers y validación.*

| Función / Clase | Firma | Qué hace |
|---|---|---|
| **clase `ParametrosBase`** | — | Parámetros comunes de datos que envía el sidebar del frontend. |
| **clase `ParametrosMarkowitz`** | — | — |
| **clase `ParametrosNSGA2`** | — | — |
| **clase `ParametrosDP`** | — | — |
| **clase `ParametrosComparacion`** | — | — |
| **clase `ParametrosAsesor`** | — | — |

## Frontend (TypeScript / React) — función por función

### `frontend/src/api/client.ts`

*Cliente HTTP tipado hacia el backend FastAPI.*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `getConfig` | `getConfig()` | — |
| `loadData` | `loadData(p: Partial<SidebarParams>)` | — |
| `optimizeMarkowitz` | `optimizeMarkowitz(p: Partial<SidebarParams> & { guardar?: boolean })` | — |
| `optimizeNSGA2` | `optimizeNSGA2(p: Partial<SidebarParams> & { guardar?: boolean })` | — |
| `optimizeDP` | `optimizeDP(p: Partial<SidebarParams> & { guardar?: boolean })` | — |
| `runComparison` | `runComparison(p: Partial<SidebarParams> & { incluir_extra?: boolean })` | — |
| `runComplexity` | `runComplexity(p: Partial<SidebarParams>)` | — |
| `getAdvisorContext` | `getAdvisorContext(p: Partial<SidebarParams>)` | — |
| `askAdvisor` | `askAdvisor(p: Partial<SidebarParams> & { pregunta: string; contexto: Record<stri…)` | — |
| `runBacktest` | `runBacktest(p: Partial<SidebarParams>)` | — |
| `getDiccionario` | `getDiccionario()` | — |
| `listRuns` | `listRuns(limite = 50)` | — |
| `downloadFile` | `downloadFile(path: string, body: unknown, filename: string)` | Descarga un archivo (Excel/PDF) devuelto por un endpoint POST. |

### `frontend/src/data/glosario.ts`

*Glosario de términos: definiciones breves reutilizadas por tooltips (ⓘ) y por la*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `g` | `g(clave: string)` | — |

### `frontend/src/components/Layout.tsx`

*Estructura general: sidebar fijo + panel de datos (donde aplica) + ruta activa.*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Layout` | `Layout()` | — |

### `frontend/src/components/Modal.tsx`

*Ventana flotante (modal) reutilizable: overlay oscuro, cierre con Esc o clic fuera.*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Modal` | `Modal({ titulo, onClose, children, ancho = 720 }: { titulo?: string; onClos…)` | — |
| `h` | `h(e: KeyboardEvent)` | — |

### `frontend/src/components/ModalAlgoritmo.tsx`

*Ventana flotante con la definición DETALLADA de un algoritmo.*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `ModalAlgoritmo` | `ModalAlgoritmo({ algoritmoId, onClose }: { algoritmoId: string; onClose: ()` | — |
| `Seccion` | `Seccion({ titulo, children }: { titulo: string; children: ReactNode })` | — |

### `frontend/src/components/PanelDatos.tsx`

*Panel de "Datos del portafolio": vista aparte (colapsable) para configurar los*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `PanelDatos` | `PanelDatos()` | — |

### `frontend/src/components/PanelParametros.tsx`

*Panel de parámetros específicos de un algoritmo, para editarlos EN SU PROPIO*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Slider` | `Slider({ label, campo, min, max, step, fmt }: { label: string; campo: keyof …)` | — |
| `PanelParametros` | `PanelParametros({ algo }: { algo: 'nsga2' | 'dp' })` | — |

### `frontend/src/components/Plot.tsx`

*Wrapper de Plotly usando la build minificada (plotly.js-dist-min) vía factory.*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Plot` | `Plot({ data, layout, height = 380, style }: Props)` | — |

### `frontend/src/components/Sidebar.tsx`

*Sidebar: navegación del sistema. Los datos del portafolio y los parámetros de*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Sidebar` | `Sidebar()` | — |

### `frontend/src/components/TarjetaTeoria.tsx`

*Tarjeta "Fundamento" que resume la teoría ADA de un módulo (paradigma, definición*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `TarjetaTeoria` | `TarjetaTeoria({ modulo }: { modulo: keyof typeof TEORIA_MODULO })` | — |

### `frontend/src/components/ui.tsx`

*Componentes de interfaz reutilizables (tarjetas, métricas, spinner, disclaimer).*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Card` | `Card({ title, subtitle, children, right }: { title?: string; subtitle?: st…)` | — |
| `Metric` | `Metric({ label, value, sub, tono, ayuda }: { label: string; value: string | …)` | — |
| `Info` | `Info({ texto }: { texto: string })` | Icono ⓘ con explicación en hover/focus (accesible). |
| `HelpBox` | `HelpBox({ titulo = '¿Cómo funciona esta sección?', children }: { titulo?: str…)` | Caja de ayuda colapsable por sección. |
| `Stepper` | `Stepper({ pasos, activo }: { pasos: string[]; activo?: number })` | Indicador de pasos del flujo recomendado. |
| `Spinner` | `Spinner({ texto = 'Calculando…' }: { texto?: string })` | — |
| `ErrorBox` | `ErrorBox({ mensaje }: { mensaje: string })` | — |
| `Disclaimer` | `Disclaimer({ texto }: { texto: string })` | — |
| `pct` | `pct(x: number, d = 2)` | Formateadores |
| `usd` | `usd(x: number)` | — |
| `num` | `num(x: number, d = 2)` | — |

### `frontend/src/context/ParamsContext.tsx`

*Estado global de los parámetros del sidebar (compartido entre todos los módulos).*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `ParamsProvider` | `ParamsProvider({ children }: { children: ReactNode })` | — |
| `setParams` | `setParams(p: Partial<SidebarParams>)` | — |
| `useParams` | `useParams()` | — |

### `frontend/src/pages/Asesor.tsx`

*Asesor IA: interpreta los resultados de la optimización en lenguaje natural*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Asesor` | `Asesor()` | — |
| `analizar` | `analizar()` | — |
| `preguntar` | `preguntar(texto: string)` | — |
| `enviar` | `enviar()` | — |

### `frontend/src/pages/Complejidad.tsx`

*Análisis de complejidad empírica: tiempo de ejecución vs. tamaño del problema,*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Complejidad` | `Complejidad()` | — |
| `analizar` | `analizar()` | — |

### `frontend/src/pages/Fundamentos.tsx`

*Fundamentos de ADA: definiciones detalladas de los algoritmos (con ventana*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Fundamentos` | `Fundamentos()` | — |

### `frontend/src/pages/Historial.tsx`

*Historial de corridas guardadas (MongoDB Atlas o almacén JSON local).*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Historial` | `Historial()` | — |
| `cargar` | `cargar()` | — |
| `resumenTexto` | `resumenTexto(c: Corrida)` | — |

### `frontend/src/pages/Home.tsx`

*Página de inicio: descripción del sistema y de los módulos/algoritmos.*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Home` | `Home()` | — |
| `cerrarIntro` | `cerrarIntro()` | — |

### `frontend/src/pages/ModeloDatos.tsx`

*Modelo de Datos: renderiza el diccionario de datos (entidades, campos, catálogo)*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `ModeloDatos` | `ModeloDatos()` | — |

### `frontend/src/pages/Modulo1.tsx`

*Módulo 1 — Datos y Markowitz: carga de datos, frontera eficiente, portafolios*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Modulo1` | `Modulo1()` | — |
| `cargarDatos` | `cargarDatos()` | — |
| `optimizar` | `optimizar()` | — |
| `exportar` | `exportar()` | — |

### `frontend/src/pages/Modulo2.tsx`

*Módulo 2 — NSGA-II (Algoritmo Genético): frente de Pareto animado, convergencia*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `sharpeDe` | `sharpeDe(r: number, v: number)` | — |
| `PiePortafolio` | `PiePortafolio({ titulo, port }: { titulo: string; port: PortafolioGA })` | — |
| `Modulo2` | `Modulo2()` | — |
| `ejecutar` | `ejecutar()` | — |
| `exportar` | `exportar()` | — |

### `frontend/src/pages/Modulo3.tsx`

*Módulo 3 — Programación Dinámica: tabla de Bellman (heatmap animado por inducción*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Modulo3` | `Modulo3()` | — |
| `ejecutar` | `ejecutar()` | — |
| `exportar` | `exportar()` | — |

### `frontend/src/pages/Modulo4.tsx`

*Módulo 4 — Comparación cruzada: overlay de riqueza, barras de métricas,*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Modulo4` | `Modulo4()` | — |
| `ejecutar` | `ejecutar()` | — |
| `exportar` | `exportar()` | — |
| `barras` | `barras(titulo: string, fmtY: string, valor: (m: CompareResponse['metodos'][0])` | — |

### `frontend/src/pages/PasoAPaso.tsx`

*Ejecución paso a paso (SSE): muestra el código del algoritmo con la línea actual*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `PasoAPaso` | `PasoAPaso()` | — |
| `detener` | `detener()` | — |
| `construirUrl` | `construirUrl()` | — |
| `iniciar` | `iniciar()` | — |
| `EstadoGrafico` | `EstadoGrafico({ estado }: { estado: Estado | null })` | — |

### `frontend/src/pages/Placeholder.tsx`

*Página temporal para módulos aún en construcción (se reemplazan en hitos M2–M5).*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Placeholder` | `Placeholder({ titulo, desc }: { titulo: string; desc: string })` | — |

### `frontend/src/pages/Reporte.tsx`

*Backtesting out-of-sample + generación de reporte PDF profesional.*

| Función / Componente | Firma | Qué hace |
|---|---|---|
| `Reporte` | `Reporte()` | — |
| `backtest` | `backtest()` | — |
| `pdf` | `pdf()` | — |
| `filaMetrica` | `filaMetrica(label: string, campo: keyof BacktestResponse['in_sample'], esPct = tr…)` | — |
