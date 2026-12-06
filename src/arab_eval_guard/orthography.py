"""Lossy matching keys and technical-span masking for Arabic response audits."""
from __future__ import annotations

import re
import unicodedata


_FOLD = str.maketrans("أإآٱىة", "اااايه")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_TICKS = re.compile(r"`+")
_TECH = re.compile(r"https?://[^\s<>]+|(?<!\w)(?:[A-Za-z]:[\\/]|\.{0,2}/)[\w.~/\\-]+", re.I)


def normalize(text: str) -> str:
    """Return a search key. Keep the source text for display."""
    if not isinstance(text, str):
        raise TypeError("Expected text")
    folded = unicodedata.normalize("NFKC", text).translate(_FOLD)
    return "".join(c for c in folded if c != "ـ" and not unicodedata.combining(c))


def _mask_inline(line: str) -> str:
    runs = list(_TICKS.finditer(line))
    next_equal: dict[int, int] = {}
    closing = [None] * len(runs)
    for i in range(len(runs) - 1, -1, -1):
        width = runs[i].end() - runs[i].start()
        closing[i] = next_equal.get(width)
        next_equal[width] = i
    chunks = []
    cursor = i = 0
    while i < len(runs):
        end_index = closing[i]
        if end_index is None:
            i += 1
            continue
        chunks.extend((line[cursor:runs[i].start()], " "))
        cursor = runs[end_index].end()
        i = end_index + 1
    return "".join(chunks) + line[cursor:]


def prose_only(text: str) -> str:
    """Mask fenced blocks, same-line code spans, URLs and explicit paths."""
    visible = []
    fence = ""
    for line in text.splitlines():
        match = _FENCE.match(line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
            continue
        if match and (match[1][0] == "~" or "`" not in match[2]):
            fence = match[1]
            continue
        visible.append(_TECH.sub(" ", _mask_inline(line)))
    return "\n".join(visible)


def arabic_tokens(text: str) -> list[str]:
    """Tokenize contiguous Arabic-script letters, excluding punctuation and digits."""
    letters = (c if c.isalpha() and "ARABIC" in unicodedata.name(c, "") else " " for c in normalize(text))
    return "".join(letters).split()
