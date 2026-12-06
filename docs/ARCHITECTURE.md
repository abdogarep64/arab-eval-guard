# Evaluation and measurement

## Processing one response

The evaluator masks technical spans before it measures scripts or tokenizes words. A line-start fence remains open until a matching fence of at least the same length. Same-line backtick runs match by exact length. Explicit paths and URLs are masked. This is a small Markdown subset. Bare package names, relative paths without a leading dot and multilingual quotations can contribute to script ratios.

Matching keys use NFKC and remove combining marks and tatweel. Alef forms, final ya and ta marbuta are folded. Contiguous Arabic-script letters form tokens. Digits and punctuation delimit them. Keep original text for display because normalization loses spelling distinctions.

Each register has a single-word dictionary and a phrase dictionary. Direct occurrences populate marker_counts. Each distinct word adds one drift point, each distinct phrase adds two. Restricted proclitic removal only adds evidence when the remainder is in a dictionary. A drift flag requires at least two total points and more than 60% of the weight outside the requested register. Marker evidence is sorted for reproducible reports. Some words occur in multiple regions. A repeated single marker cannot establish a dialect change by itself.

## Measurements

| Flag | Trigger | Score deduction |
|---|---|---:|
| NO_ARABIC | No Arabic-script word in visible prose | 40 |
| UNEXPECTED_SCRIPT | Common Han, kana or Cyrillic code point in visible prose | 30 |
| LATIN_RATIO | More than 20% of alphabetic characters have Latin Unicode names | 12 |
| POSSIBLE_DIALECT_DRIFT | Competing register weight exceeds the threshold above | 20 |
| REPETITION | At least nine tokens and duplicate fraction of word trigrams or fourgrams exceeds 30% | 18 |
| UNBALANCED_BIDI | Unmatched embedding or isolate control, including an open one at a paragraph break | 25 |

Scores start at 100 and are clamped at zero. The default audit gate fails for any flag. The repetition measure is one minus the fraction of unique n-grams. Overlap is intentional. BiDi matching handles implicit closure of embeddings within a closed isolate. Script ranges are screening rules and omit rare blocks and many other scripts.

## Dataset costs

Audits process one line at a time and keep a set of seen IDs for uniqueness. JSONL output uses memory proportional to one response plus the ID set. Aggregate reports retain row results. Paired comparison stores both result sets and requires matching ID sets. Each pair has the same weight in its dialect mean. Rules run in linear time in response length for a fixed vocabulary and bounded n-gram widths, aside from sorting distinct evidence.

## Reproducible fixture benchmark

Run `python benchmarks/check.py` after installing the package. The script scores each original example in `benchmarks/rules.jsonl` and checks the observed flag set against its expected set. It prints every mismatching ID and exits 1 for a mismatch. This small, versioned fixture set is released under the project's MIT license. Coverage includes clean responses, register shifts, code, bidirectional text and repeated phrases.

The fixture result measures implementation agreement on hand-authored examples. Evaluating dialect accuracy on real traffic requires an independently annotated sample, known register targets and review of legitimate code switching. A single score cannot assess truthfulness, translation accuracy or safety.
