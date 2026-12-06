# Arabic Eval Guard

Review Arabic LLM responses before shipping a model or prompt change. The Python SDK and command-line tool flag unexpected scripts, heavy Latin-script use, repeated phrases, unbalanced bidirectional controls, missing Arabic prose and possible register shifts. They run offline with the Python standard library. The optional web interface uses FastAPI.

## Run a paired comparison

From a checkout with Python 3.10 or newer, run the following commands.

```shell
python -m pip install .
arab-eval-guard compare examples/sample.jsonl examples/candidate.jsonl --format markdown
```

The examples contain the same two IDs in different orders. The candidate fixes one Egyptian-register response. The comparison reports one win, one tie and a mean rule-score change of +10 for Egyptian. Add `--fail-on-regression` to exit with status 1 if any paired response loses points.

## Audit a response

```python
from arab_eval_guard import evaluate

result = evaluate("بناء على ذلك، ينبغي مراجعة الملف.", dialect="egyptian")
print(result["flags"])           # ['POSSIBLE_DIALECT_DRIFT']
print(result["markers"]["msa"])  # matched lexical evidence
```

Use `arab-eval-guard validate examples/sample.jsonl` to check the input schema. Use `arab-eval-guard evaluate examples/sample.jsonl --format json` for a full report. A flagged record results in exit 1 by default. Bare filenames continue to select the streaming JSONL audit.

## Try the dashboard

```shell
python -m pip install ".[web]"
python -m uvicorn arab_eval_guard.web:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/` for the dashboard, or `/docs` for the interactive API reference. The service processes responses in memory. The same SDK runs behind both interfaces.

## Interpreting results

The register dictionaries cover Egyptian, Gulf, Levantine and Modern Standard Arabic. Shared vocabulary, deliberate quotations and multilingual responses need a human reviewer. A pass can also mean the response contained too little lexical evidence. Scores measure rule penalties. They do not establish factual accuracy or linguistic quality.

The examples and benchmark fixtures were authored for this project and are distributed under the repository's MIT license. Development used AI assistance.

[CLI and API guide](docs/USAGE.md) · [الدليل بالعربية](docs/AR.md) · [Rule design and benchmark](docs/ARCHITECTURE.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)
