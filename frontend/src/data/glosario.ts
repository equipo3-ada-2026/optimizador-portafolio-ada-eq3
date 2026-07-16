// Glosario de términos: definiciones breves reutilizadas por tooltips (ⓘ) y por la
// página de Fundamentos. Clave = término normalizado.
export const GLOSARIO: Record<string, string> = {
  sharpe: 'Ratio de Sharpe: retorno excedente sobre la tasa libre de riesgo por unidad de volatilidad. Mayor = mejor eficiencia riesgo-retorno.',
  sortino: 'Ratio de Sortino: como el Sharpe, pero solo penaliza la volatilidad a la baja (downside). Mayor = mejor.',
  volatilidad: 'Volatilidad: desviación estándar anualizada de los retornos. Mide el riesgo total del portafolio.',
  retorno_anual: 'Retorno esperado anualizado del portafolio (μ = media de retornos diarios × 252).',
  var: 'VaR 95% (Value at Risk): pérdida potencial que no se excede con 95% de confianza en un día.',
  cvar: 'CVaR 95% (Expected Shortfall): pérdida media en el peor 5% de los casos (cola). Complementa al VaR.',
  drawdown: 'Máximo Drawdown: mayor caída porcentual pico-a-valle de la riqueza. Mide la peor racha.',
  hypervolume: 'Hypervolume: área/volumen dominado por el frente de Pareto respecto a un punto de referencia. Sube al converger (más y mejores soluciones).',
  igd: 'IGD (Inverted Generational Distance): distancia media del frente de referencia al frente obtenido. Baja al converger.',
  pareto: 'Dominancia de Pareto: una solución domina a otra si no es peor en ningún objetivo y es mejor en al menos uno. El frente de Pareto son las soluciones no dominadas.',
  frontera: 'Frontera eficiente: conjunto de portafolios con el mínimo riesgo para cada nivel de retorno (Markowitz).',
  max_sharpe: 'Portafolio tangente: el de mayor ratio de Sharpe sobre la frontera eficiente.',
  min_varianza: 'Portafolio de mínima varianza global: el de menor riesgo posible.',
  rebalanceo: 'Rebalanceo: reajustar los pesos del portafolio a su objetivo cada cierto periodo; puede implicar costos de transacción.',
  turnover: 'Turnover: suma de cambios absolutos de pesos al rebalancear; determina el costo de transacción.',
  bellman: 'Ecuación de Bellman: relación recursiva que expresa el valor óptimo en función del valor óptimo de los subproblemas (base de la Programación Dinámica).',
  crowding: 'Crowding distance: medida de qué tan aislada está una solución en el frente; NSGA-II la usa para preservar diversidad.',
  elitismo: 'Elitismo: conservar a los mejores individuos entre generaciones (en NSGA-II, seleccionando de padres+hijos).',
  metropolis: 'Criterio de Metrópolis: en Recocido Simulado, acepta soluciones peores con probabilidad exp(−Δ/T), que decrece al enfriar.',
}

export const g = (clave: string): string | undefined => GLOSARIO[clave]
