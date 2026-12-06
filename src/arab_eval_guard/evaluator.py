"""Deterministic diagnostics for Arabic-language prose."""
from __future__ import annotations

import re
import unicodedata
from typing import TypedDict

from .lexicons import dialect_name, marker_evidence
from .orthography import arabic_tokens, prose_only


class Result(TypedDict):
    dialect: str
    marker_counts: dict[str, int]
    marker_weights: dict[str, int]
    markers: dict[str, list[str]]
    arabic_words: int
    latin_ratio: float
    repeated_trigrams: float
    repeated_fourgrams: float
    flags: list[str]
    score: int
    passed: bool


PENALTIES = {"NO_ARABIC": 40, "UNEXPECTED_SCRIPT": 30, "LATIN_RATIO": 12,
             "POSSIBLE_DIALECT_DRIFT": 20, "REPETITION": 18, "UNBALANCED_BIDI": 25}
_FOREIGN = re.compile(r"[\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\u0400-\u052f]")
_EMBED = {"LRE", "RLE", "LRO", "RLO"}
_ISOLATE = {"LRI", "RLI", "FSI"}


def unbalanced_bidi(text: str) -> bool:
    """Check explicit formatting and isolate controls within each paragraph."""
    stack = []
    for char in text:
        kind = unicodedata.bidirectional(char)
        if kind in _EMBED:
            stack.append("embed")
        elif kind in _ISOLATE:
            stack.append("isolate")
        elif kind == "PDF":
            if not stack or stack.pop() != "embed":
                return True
        elif kind == "PDI":
            while stack and stack[-1] == "embed":
                stack.pop()
            if not stack:
                return True
            stack.pop()
        elif kind == "B" and stack:
            return True
    return bool(stack)


def repeat_ratio(words: list[str], width: int) -> float:
    count = len(words) - width + 1
    if count <= 0:
        return 0.0
    unique = set(zip(*(words[offset:] for offset in range(width))))
    return 1 - len(unique) / count


def evaluate(text: str, dialect: str = "msa") -> Result:
    """Audit one response. Flags and measurements are stable across repeated calls."""
    target = dialect_name(dialect)
    if not isinstance(text, str):
        raise TypeError("Expected text")
    prose = prose_only(text)
    words = arabic_tokens(prose)
    hits, weights, evidence = marker_evidence(words)
    letters = [char for char in prose if char.isalpha()]
    ratio = sum("LATIN" in unicodedata.name(c, "") for c in letters) / max(1, len(letters))
    total = sum(weights.values())
    trigrams, fourgrams = repeat_ratio(words, 3), repeat_ratio(words, 4)
    checks = {
        "NO_ARABIC": not words,
        "UNEXPECTED_SCRIPT": bool(_FOREIGN.search(prose)),
        "LATIN_RATIO": ratio > 0.20,
        "POSSIBLE_DIALECT_DRIFT": total >= 2 and total - weights[target] > 0.6 * total,
        "REPETITION": len(words) >= 9 and max(trigrams, fourgrams) > 0.30,
        "UNBALANCED_BIDI": unbalanced_bidi(prose),
    }
    flags = [key for key, triggered in checks.items() if triggered]
    return Result(dialect=target, marker_counts=hits, marker_weights=weights, markers=evidence,
                  arabic_words=len(words), latin_ratio=round(ratio, 4),
                  repeated_trigrams=round(trigrams, 4), repeated_fourgrams=round(fourgrams, 4),
                  flags=flags, score=max(0, 100 - sum(PENALTIES[f] for f in flags)), passed=not flags)
