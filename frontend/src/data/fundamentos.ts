// Contenido teórico del curso de Análisis y Diseño de Algoritmos (ADA), usado por
// la página Fundamentos y por las tarjetas de teoría de cada módulo.

export interface Definicion { termino: string; definicion: string; modulo?: string }
export interface SeccionTeoria { id: string; titulo: string; icono: string; items: Definicion[] }

export const SECCIONES: SeccionTeoria[] = [
  {
    id: 'asintotica', titulo: 'Notación asintótica (complejidad)', icono: '📈',
    items: [
      { termino: 'O(f(n)) — cota superior', definicion: 'g(n) ∈ O(f(n)) si existe c>0 y n₀ tal que g(n) ≤ c·f(n) para todo n ≥ n₀. Acota el crecimiento por arriba (peor caso).', modulo: '/complejidad' },
      { termino: 'Ω(f(n)) — cota inferior', definicion: 'g(n) ∈ Ω(f(n)) si g(n) ≥ c·f(n) para todo n ≥ n₀. Acota el crecimiento por abajo (mejor caso).' },
      { termino: 'Θ(f(n)) — cota ajustada', definicion: 'g(n) ∈ Θ(f(n)) si g(n) ∈ O(f(n)) y g(n) ∈ Ω(f(n)). El crecimiento es exactamente del orden de f(n).' },
      { termino: 'Órdenes comunes', definicion: 'O(1) constante < O(log n) < O(n) lineal < O(n log n) < O(n²) cuadrática < O(2ⁿ) exponencial.' },
    ],
  },
  {
    id: 'paradigmas', titulo: 'Paradigmas de diseño de algoritmos', icono: '🧩',
    items: [
      { termino: 'Algoritmos voraces (greedy)', definicion: 'Construyen la solución tomando en cada paso la opción localmente óptima. Rápidos, pero no siempre dan el óptimo global.' },
      { termino: 'Programación Dinámica', definicion: 'Resuelve problemas con subestructura óptima y subproblemas superpuestos combinando soluciones de subproblemas (memorización / tabla). Base: ecuación de Bellman.', modulo: '/modulo3' },
      { termino: 'Ramificación y poda (Branch & Bound)', definicion: 'Explora un árbol de decisiones y descarta ramas (poda) cuando una cota superior demuestra que no mejorarán la mejor solución. Reduce el espacio exponencial.', modulo: '/pasoapaso' },
      { termino: 'Metaheurísticas', definicion: 'Estrategias de búsqueda aproximada para problemas difíciles: evolutivos (genéticos), recocido simulado, etc. No garantizan el óptimo pero escalan bien.', modulo: '/modulo2' },
    ],
  },
  {
    id: 'dp', titulo: 'Programación Dinámica y recurrencias', icono: '♟️',
    items: [
      { termino: 'Subestructura óptima', definicion: 'La solución óptima del problema se compone de soluciones óptimas de sus subproblemas.' },
      { termino: 'Ecuación de Bellman', definicion: 'V_t(a) = max_a′ [ recompensa(a′) − costo(a→a′) + V_{t+1}(a′) ], con condición terminal V_T = 0. Se resuelve por inducción hacia atrás (backward induction).', modulo: '/modulo3' },
      { termino: 'Recurrencia', definicion: 'Ecuación que define el valor de un problema en términos de instancias más pequeñas; su despliegue determina la complejidad (p. ej. T·S² para la tabla DP).' },
      { termino: 'Invariante de bucle', definicion: 'Propiedad que se mantiene verdadera antes y después de cada iteración; sirve para demostrar la correctitud del algoritmo.' },
    ],
  },
  {
    id: 'genetico', titulo: 'Algoritmos genéticos (NSGA-II)', icono: '🧬',
    items: [
      { termino: 'Dominancia de Pareto', definicion: 'x domina a y si x no es peor en ningún objetivo y es mejor en al menos uno. El frente de Pareto son las soluciones no dominadas.', modulo: '/modulo2' },
      { termino: 'Selección · cruce · mutación', definicion: 'Operadores evolutivos: selección (torneo por dominancia), cruce SBX (recombina padres) y mutación polinomial (perturba genes).', modulo: '/pasoapaso' },
      { termino: 'Crowding distance y elitismo', definicion: 'NSGA-II ordena por frentes no dominados y usa crowding distance para diversidad; el elitismo conserva a los mejores de padres+hijos.' },
      { termino: 'Hypervolume e IGD', definicion: 'Métricas de calidad del frente: el hypervolume (área dominada) crece y el IGD (distancia a la referencia) decrece al converger.', modulo: '/modulo2' },
    ],
  },
  {
    id: 'metaheuristicas', titulo: 'Otras metaheurísticas y optimización', icono: '🔥',
    items: [
      { termino: 'Recocido simulado (Simulated Annealing)', definicion: 'Búsqueda local que acepta soluciones peores con probabilidad exp(−Δ/T) (criterio de Metrópolis); la temperatura T baja gradualmente (enfriamiento).', modulo: '/pasoapaso' },
      { termino: 'Optimización con restricciones (SLSQP)', definicion: 'Markowitz minimiza wᵀΣw sujeto a Σw=1 y w≥0 con Programación Cuadrática Secuencial (SLSQP).', modulo: '/modulo1' },
      { termino: 'Restricción de cardinalidad', definicion: 'Limitar el nº de activos con peso no nulo (a lo más K). Hace el problema combinatorio; se aborda con Branch & Bound.', modulo: '/pasoapaso' },
    ],
  },
]

// Teoría breve por módulo (para las tarjetas "Fundamento").
export const TEORIA_MODULO: Record<string, { paradigma: string; definicion: string; complejidad: string }> = {
  modulo1: {
    paradigma: 'Optimización con restricciones (SLSQP)',
    definicion: 'Modelo media-varianza de Markowitz: minimiza el riesgo wᵀΣw para cada retorno objetivo, con Σw=1 y w≥0. La frontera eficiente es el lugar geométrico de esos óptimos.',
    complejidad: 'O(n) en el nº de puntos de la frontera',
  },
  modulo2: {
    paradigma: 'Metaheurística evolutiva (Algoritmo Genético)',
    definicion: 'NSGA-II optimiza dos objetivos en conflicto (retorno vs. riesgo) evolucionando una población; devuelve el frente de Pareto de soluciones no dominadas.',
    complejidad: 'O(NGEN · M · MU²)',
  },
  modulo3: {
    paradigma: 'Programación Dinámica (inducción de Bellman)',
    definicion: 'Rebalanceo multiperiodo: se elige la asignación óptima en cada periodo resolviendo la recurrencia de Bellman hacia atrás, penalizando los costos de transacción.',
    complejidad: 'O(T · S²) (T periodos, S estados)',
  },
  modulo4: {
    paradigma: 'Integración y comparación',
    definicion: 'Ejecuta todos los métodos sobre la misma trayectoria y los ordena por métricas ajustadas por riesgo (Sharpe) para un ranking objetivo.',
    complejidad: 'suma de las complejidades de los métodos comparados',
  },
}
