// Información DETALLADA de cada algoritmo, para la ventana flotante (modal) y la
// página de Fundamentos. Redactada de forma didáctica para el curso de ADA.

export interface AlgoritmoDetalle {
  id: string
  nombre: string
  icono: string
  paradigma: string
  resumen: string
  definicion: string[]          // párrafos
  pasos: string[]               // cómo funciona, paso a paso
  formula?: string
  complejidad: string
  complejidadNota: string
  ventajas: string[]
  limitaciones: string[]
  referencia: string
  modulo?: string
}

export const ALGORITMOS: Record<string, AlgoritmoDetalle> = {
  markowitz: {
    id: 'markowitz', nombre: 'Markowitz (Media-Varianza)', icono: '📊',
    paradigma: 'Optimización con restricciones (Programación Cuadrática — SLSQP)',
    resumen: 'Selecciona los pesos del portafolio que minimizan el riesgo para un retorno objetivo, formando la frontera eficiente.',
    definicion: [
      'El modelo de media-varianza de Markowitz (1952) formaliza la diversificación: el riesgo de un portafolio no es el promedio de los riesgos individuales, sino que depende de las covarianzas entre activos.',
      'Se busca el vector de pesos w que minimiza la varianza wᵀΣw (riesgo) sujeto a alcanzar un retorno esperado wᵀμ, que los pesos sumen 1 y que sean no negativos (long-only). Variando el retorno objetivo se obtiene la frontera eficiente.',
    ],
    pasos: [
      'Calcular el vector de retornos esperados μ y la matriz de covarianza Σ a partir de los retornos históricos.',
      'Resolver el portafolio de mínima varianza global (min wᵀΣw).',
      'Barrer retornos objetivo entre el mínimo y el máximo, resolviendo en cada punto min wᵀΣw sujeto a wᵀμ = r*.',
      'Identificar el portafolio de máximo Sharpe (tangente) y el de mínima varianza.',
    ],
    formula: 'min  wᵀΣw   s.a.   wᵀμ = r*,   Σᵢwᵢ = 1,   wᵢ ≥ 0',
    complejidad: 'O(n)', complejidadNota: 'Lineal en el nº de puntos de la frontera; cada punto es una optimización SLSQP.',
    ventajas: ['Base teórica sólida y clásica', 'Solución exacta y rápida', 'Cuantifica el beneficio de diversificar'],
    limitaciones: ['Asume retornos y covarianzas estables', 'Sensible a errores de estimación de μ', 'Un solo objetivo a la vez'],
    referencia: 'Markowitz, H. (1952). Portfolio Selection. Journal of Finance, 7(1), 77–91.',
    modulo: '/modulo1',
  },
  nsga2: {
    id: 'nsga2', nombre: 'NSGA-II (Algoritmo Genético)', icono: '🧬',
    paradigma: 'Metaheurística evolutiva multiobjetivo',
    resumen: 'Evoluciona una población de portafolios para aproximar el frente de Pareto entre retorno y riesgo.',
    definicion: [
      'NSGA-II (Non-dominated Sorting Genetic Algorithm II) resuelve problemas con objetivos en conflicto sin combinarlos en uno solo: en lugar de una única solución, produce el frente de Pareto de soluciones no dominadas.',
      'Cada individuo es un portafolio (vector de pesos). La población evoluciona por selección, cruce y mutación; el ordenamiento por no-dominancia y la crowding distance guían la búsqueda hacia un frente bien distribuido.',
    ],
    pasos: [
      'Inicializar una población aleatoria de portafolios y evaluar sus objetivos (retorno, riesgo).',
      'Ordenar por frentes de no-dominancia y calcular la crowding distance (diversidad).',
      'Seleccionar padres por torneo binario (dominancia + diversidad).',
      'Cruzar (SBX) y mutar (polinomial) para generar hijos.',
      'Unir padres + hijos y quedarse con los mejores (elitismo). Repetir por NGEN generaciones.',
    ],
    formula: 'objetivos: max wᵀμ  y  min √(wᵀΣw)   ·   x domina a y si es ≥ en todo y > en algo',
    complejidad: 'O(NGEN · M · MU²)', complejidadNota: 'Por generación, el ordenamiento no dominado cuesta O(M·MU²) (M objetivos, MU individuos).',
    ventajas: ['Da todo el frente de Pareto, no una sola solución', 'No requiere convexidad', 'Explora soluciones que Markowitz no considera'],
    limitaciones: ['No garantiza el óptimo global', 'Resultados dependen de parámetros y azar', 'Más costoso que la solución analítica'],
    referencia: 'Deb, K. et al. (2002). NSGA-II. IEEE Trans. Evolutionary Computation, 6(2), 182–197.',
    modulo: '/modulo2',
  },
  dp: {
    id: 'dp', nombre: 'Programación Dinámica (Bellman)', icono: '♟️',
    paradigma: 'Programación Dinámica (inducción hacia atrás)',
    resumen: 'Decide la asignación óptima en cada periodo resolviendo la recurrencia de Bellman con costos de transacción.',
    definicion: [
      'La Programación Dinámica resuelve problemas con subestructura óptima y subproblemas superpuestos, combinando soluciones parciales guardadas en una tabla.',
      'Aquí el estado es la fracción asignada al portafolio riesgoso frente al seguro, discretizada en una grilla. La ecuación de Bellman calcula, hacia atrás, la mejor política de rebalanceo periodo a periodo, penalizando el turnover con el costo de transacción λ.',
    ],
    pasos: [
      'Definir las anclas: portafolio seguro (mínima varianza) y riesgoso (máximo Sharpe).',
      'Discretizar el estado (fracción al riesgoso) en una grilla y fijar la condición terminal V_T = 0.',
      'Para cada periodo t (de T−1 hacia 0) y cada estado, elegir la asignación a′ que maximiza recompensa − costo + valor futuro.',
      'Guardar la política óptima y simular las estrategias sobre la trayectoria real de precios.',
    ],
    formula: 'V_t(a) = max_a′ [ log(1 + r_t(a′)) − λ·|a′ − a|·L + V_{t+1}(a′) ],   V_T = 0',
    complejidad: 'O(T · S²)', complejidadNota: 'T periodos × S estados actuales × S estados destino (doble bucle de la recurrencia).',
    ventajas: ['Da la política óptima global (bajo el modelo)', 'Incorpora costos de transacción y el tiempo', 'Determinista y reproducible'],
    limitaciones: ['La discretización crece con el nº de estados (maldición de la dimensionalidad)', 'Depende del modelo de estados elegido'],
    referencia: 'Bellman, R. (1957). Dynamic Programming. Princeton University Press. · Vaezi et al. (2022), PLoS ONE 17(8).',
    modulo: '/modulo3',
  },
  branch_and_bound: {
    id: 'branch_and_bound', nombre: 'Branch & Bound (cardinalidad)', icono: '🌳',
    paradigma: 'Ramificación y poda (búsqueda exhaustiva con poda)',
    resumen: 'Selecciona a lo más K activos maximizando el Sharpe, podando ramas que no pueden mejorar la mejor solución.',
    definicion: [
      'Branch & Bound explora un árbol de decisiones (incluir/excluir cada activo) buscando la mejor combinación, pero descarta (poda) ramas completas cuando una cota superior demuestra que no superarán a la mejor solución hallada.',
      'La restricción de cardinalidad (a lo más K activos) hace el problema combinatorio; la poda evita recorrer las 2ⁿ combinaciones posibles.',
    ],
    pasos: [
      'Partir de la raíz (ningún activo decidido) con la mejor solución = −∞.',
      'En cada nodo, calcular una cota superior del Sharpe alcanzable; si no supera al mejor actual, podar.',
      'Si no se poda, ramificar: una rama incluye el activo, otra lo excluye (respetando K).',
      'En las hojas (selección completa), evaluar el Sharpe y actualizar la mejor solución.',
    ],
    formula: 'poda: cota_superior(nodo) ≤ mejor  ⇒  descartar la rama',
    complejidad: 'O(2ⁿ) peor caso · O(nᴷ) acotado', complejidadNota: 'El árbol tiene 2ⁿ hojas; la poda y la cardinalidad K lo reducen a ~O(nᴷ).',
    ventajas: ['Encuentra el óptimo exacto con cardinalidad', 'La poda ahorra enorme cómputo', 'Útil cuando se limita el nº de activos'],
    limitaciones: ['Exponencial en el peor caso', 'La eficiencia depende de la calidad de la cota'],
    referencia: 'Land, A. & Doig, A. (1960). An Automatic Method of Solving Discrete Programming Problems. Econometrica.',
    modulo: '/pasoapaso',
  },
  simulated_annealing: {
    id: 'simulated_annealing', nombre: 'Simulated Annealing (Recocido Simulado)', icono: '🔥',
    paradigma: 'Metaheurística de búsqueda local estocástica',
    resumen: 'Optimiza los pesos aceptando a veces soluciones peores para escapar de óptimos locales, enfriando gradualmente.',
    definicion: [
      'Inspirado en el recocido de metales: a alta temperatura el sistema explora libremente; al enfriarse, se estabiliza en un mínimo de energía.',
      'Parte de una solución y en cada paso genera un vecino; si mejora, lo acepta; si empeora, lo acepta con probabilidad exp(−Δ/T). La temperatura T baja gradualmente, reduciendo la exploración a favor de la explotación.',
    ],
    pasos: [
      'Iniciar con una solución aleatoria y una temperatura alta T₀.',
      'Generar un vecino perturbando los pesos y medir el cambio de costo Δ.',
      'Aceptar si Δ < 0, o con probabilidad exp(−Δ/T) si Δ ≥ 0 (criterio de Metrópolis).',
      'Enfriar T ← α·T y repetir hasta la temperatura mínima; conservar la mejor solución vista.',
    ],
    formula: 'P(aceptar peor) = exp(−Δ / T)   ·   T ← α·T   (0 < α < 1)',
    complejidad: 'O(iteraciones)', complejidadNota: 'Depende del nº de temperaturas × iteraciones por temperatura, no del tamaño de forma exponencial.',
    ventajas: ['Escapa de óptimos locales', 'Simple y general', 'Buen balance exploración/explotación'],
    limitaciones: ['No garantiza el óptimo', 'Sensible al esquema de enfriamiento', 'Resultados estocásticos'],
    referencia: 'Kirkpatrick, S. et al. (1983). Optimization by Simulated Annealing. Science, 220(4598).',
    modulo: '/pasoapaso',
  },
  comparacion: {
    id: 'comparacion', nombre: 'Comparación cruzada', icono: '🏆',
    paradigma: 'Integración y evaluación',
    resumen: 'Ejecuta todos los métodos sobre los mismos datos y los ordena por métricas ajustadas por riesgo.',
    definicion: [
      'El módulo de comparación no es un algoritmo nuevo: simula la riqueza de cada método (Buy&Hold, Markowitz, NSGA-II, DP, Risk Parity) sobre la misma trayectoria y capital.',
      'Calcula métricas homogéneas (Sharpe, retorno, volatilidad, drawdown) y produce un ranking automático, permitiendo comparar objetivamente los paradigmas.',
    ],
    pasos: [
      'Obtener los pesos/estrategia de cada método.',
      'Simular la evolución de riqueza de todos con el mismo capital y frecuencia.',
      'Calcular métricas comparables y ordenar por Sharpe y por riqueza final.',
    ],
    complejidad: 'suma de complejidades', complejidadNota: 'Corre cada método una vez; el costo es la suma de sus complejidades.',
    ventajas: ['Comparación justa y objetiva', 'Ranking automático', 'Evidencia el valor de optimizar'],
    limitaciones: ['Resultados atados al periodo evaluado', 'No predice el futuro'],
    referencia: 'Sharpe, W. (1966). Mutual Fund Performance. Journal of Business.',
    modulo: '/modulo4',
  },
}

// Mapa módulo → algoritmo (para abrir el modal desde cada módulo).
export const MODULO_ALGORITMO: Record<string, string> = {
  modulo1: 'markowitz', modulo2: 'nsga2', modulo3: 'dp', modulo4: 'comparacion',
}
