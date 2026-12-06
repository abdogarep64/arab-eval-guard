# Contributing

Use Python 3.10 or later. Install with python -m pip install -e . and run python -m unittest discover -s tests -v before submitting a pull request.

Describe the problem, proposed change, and reproducible test cases. For dialect lexicon changes, explain regional ambiguity and provide examples with appropriate licenses. Do not submit private employer datasets, personal information or confidential model outputs.

Heuristic flags are not ground truth. Report false positives and false negatives, and distinguish synthetic examples from human-annotated benchmarks. AI-assisted contributions should be reviewed by the contributor.

## Running the complete interface suite

Use a feature branch. Install the package with its test extras and run the suites from the repository root.

```shell
python -m pip install -e ".[web,test-web]"
python -m unittest discover -s tests -v
python benchmarks/check.py
```

For a rule change, include a minimal failing example, the corrected behavior and a plausible counterexample. For a lexicon addition, explain the relevant register and any shared regional use. Provide examples you have permission to publish. Avoid proprietary work samples. Document changes to flags, scores, input schema and CLI exit codes.
