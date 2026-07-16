# Diccionario de datos — Ernesto Investing AI

Modelo de datos del sistema: documento de MongoDB, estructuras de mercado, catálogo de empresas y contratos JSON de la API.

## Corrida (MongoDB · colección 'runs')

*Documento MongoDB / JSON* — Registro de cada ejecución de un módulo de optimización. Almacén: MongoDB Atlas si hay MONGODB_URI; si no, data_cache/runs.json. Índices: creado (desc), modulo, schema_version.

| Campo | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `id` | string | Identificador único (uuid4 hex de 12 chars). En Mongo también es _id. | c902dae30186 |
| `schema_version` | int | Versión del esquema del documento (para migraciones). | 1 |
| `creado` | string (ISO-8601 UTC) | Fecha y hora de creación de la corrida. | 2026-07-16T02:20:32Z |
| `modulo` | string (enum) | Módulo que generó la corrida: markowitz | nsga2 | dp | comparacion. | markowitz |
| `parametros` | object | Parámetros del request (tickers, fechas, capital, params del algoritmo). | {tickers:[...], capital:100000} |
| `resumen` | object | Métricas resumidas (forma según módulo). | {sharpe:0.45, riqueza_final:478551} |
| `resultado` | object | Payload completo (pesos, trayectorias, ranking…). | {max_sharpe:{...}} |
| `proveniencia` | object | Trazabilidad de los datos usados (ver entidad Proveniencia). | {fuente:'Yahoo Finance'…} |

## Proveniencia (embebida en Corrida y en /api/data/load)

*Objeto JSON* — Metadatos de procedencia de los datos de mercado, para trazabilidad.

| Campo | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `fuente` | string | Origen de los datos: Yahoo Finance (en vivo) o dataset offline. | Yahoo Finance (en vivo) |
| `tickers` | string[] | Símbolos efectivamente cargados. | ['FSM','BVN',…] |
| `fecha_inicio` | string (YYYY-MM-DD) | Primera fecha del dataset cargado. | 2015-01-02 |
| `fecha_fin` | string (YYYY-MM-DD) | Última fecha del dataset cargado. | 2024-12-31 |
| `n_registros` | int | Número de filas (días de trading) del dataset. | 2609 |
| `fecha_descarga` | string (ISO-8601 UTC) | Momento de carga/descarga de los datos. | 2026-07-16T02:20:32Z |

## DatosMercado (estructuras del motor)

*DataFrames / Series (pandas)* — Estructuras internas de portfolio_core.data.preparar_datos(). No se persisten; se recalculan.

| Campo | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `precios` | DataFrame [Fecha × tickers] | Precios de cierre ajustados; índice = Fecha (días hábiles). | float |
| `retornos` | DataFrame [Fecha × tickers] | Retornos logarítmicos diarios = ln(P_t / P_{t-1}). | float |
| `mu` | Series [tickers] | Retorno esperado anualizado = media(retornos) × 252. | 0.152 |
| `sigma` | DataFrame [tickers × tickers] | Matriz de covarianza anualizada = cov(retornos) × 252. | float |
| `reporte` | object | Calidad por activo: registros, rango, precios, variación, faltantes. | {…} |

## Empresa (catálogo)

*Objeto JSON (GET /api/catalogo/empresas)* — Metadatos del universo de activos (config.EMPRESAS_METADATA).

| Campo | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `ticker` | string (clave) | Símbolo de Yahoo Finance. | VOLCABC1.LM |
| `nombre_completo` | string | Razón social. | Volcan Compañía Minera S.A.A. |
| `nombre_corto` | string | Nombre corto para la UI. | Volcan |
| `sector` | string | Sector económico. | Minería |
| `bolsa` | string | Bolsa de cotización. | BVL |
| `descripcion` | string | Descripción breve. | Minera peruana: zinc, plomo, plata y cobre. |

## Contratos JSON de la API (endpoints principales)

*Respuestas REST* — Formas principales devueltas por los endpoints (validadas por response_model de Pydantic; ver /docs).

| Campo | Tipo | Descripción | Ejemplo |
|---|---|---|---|
| `/api/data/load` | object | tickers, fuente, proveniencia, reporte[], series_normalizadas, mu, correlacion. |  |
| `/api/markowitz/optimize` | object | frontera, individuales, max_sharpe, min_varianza, riqueza, metricas. |  |
| `/api/nsga2/optimize` | object | frente[], representativos, convergencia, snapshots[], riqueza, metricas. |  |
| `/api/dp/optimize` | object | grid, tabla_dp[][], politica[][], estrategias, metricas, eventos_rebalanceo. |  |
| `/api/compare/run` | object | metodos[], ranking{por_sharpe,por_riqueza,ganador}, fechas. |  |
| `/api/complexity/run` | object | analisis[]{algoritmo, sizes, times, teorica, ajuste}. |  |
| `/api/backtest/run` | object | pesos, in_sample, out_sample, serie_train, serie_test, fecha_corte. |  |
| `/api/stream/{algo}` | SSE | eventos: init(codigo) · paso(linea,consola,estado) · fin. |  |

## Catálogo de empresas

| Ticker | Nombre | Sector | Bolsa |
|---|---|---|---|
| `FSM` | Fortuna Silver Mines Inc. | Minería | NYSE |
| `VOLCABC1.LM` | Volcan Compañía Minera S.A.A. | Minería | BVL |
| `ABX.TO` | Barrick Gold Corporation | Minería | TSX |
| `BVN` | Compañía de Minas Buenaventura S.A.A. | Minería | NYSE |
| `BHP` | BHP Group Limited | Minería | NYSE |
