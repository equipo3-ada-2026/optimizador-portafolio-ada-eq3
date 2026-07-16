"""
Ernesto Investing AI — Motor de optimización de portafolio (portfolio_core).

Librería Python pura y testeable que implementa los algoritmos del curso ADA:
Markowitz (media-varianza), NSGA-II (algoritmo genético), Programación Dinámica
(rebalanceo de Bellman) y algoritmos complementarios. Es la fuente única de
verdad consumida por el backend FastAPI y por los notebooks de Colab.
"""
from . import config  # noqa: F401

__version__ = "0.1.0"
__all__ = ["config", "data", "metrics", "markowitz"]
