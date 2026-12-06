"""Offline heuristic Arabic response evaluation."""
from .evaluator import Result, evaluate
from .lexicons import DIALECTS, LEX
from .orthography import normalize

__all__ = ["DIALECTS", "LEX", "Result", "evaluate", "normalize"]
