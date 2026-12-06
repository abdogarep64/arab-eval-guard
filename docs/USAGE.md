# Arabic Eval Guard

Early-stage offline Python toolkit for heuristic Arabic response QA. Supports Egyptian, Gulf, Levantine and MSA lexical markers, unexpected scripts, Latin character ratio and repeated trigrams.

## Install
```sh
python -m pip install .
python -m unittest discover -s tests -v
arab-eval-guard examples/sample.jsonl
```
The CLI emits JSONL. Exit 0 means no flags, 1 means flagged responses, 2 means invalid input. The example intentionally includes a flagged response.

## Python API
```python
from arab_eval_guard import evaluate
print(evaluate("دلوقتي عايز اعرف ازاي", "egyptian"))
```

## Limitations
Small manually defined lexicons are not validated dialect classifiers. Legitimate multilingual text can be flagged. This tool does not measure factual accuracy, safety or overall language quality. Human review is necessary. Examples are synthetic. No external adoption or benchmark accuracy is claimed.

Initial implementation developed with AI assistance.
