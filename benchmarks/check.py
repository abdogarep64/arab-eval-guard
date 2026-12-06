"""Reproduce the rule-fixture benchmark with the installed SDK."""
from __future__ import annotations

import json
from pathlib import Path
from arab_eval_guard import evaluate


def main() -> int:
    cases = Path(__file__).with_name("rules.jsonl").read_text(encoding="utf-8").splitlines()
    errors = []
    for row in map(json.loads, cases):
        flags = evaluate(row["response"], row.get("dialect", "msa"))["flags"]
        if set(flags) != set(row["expected"]):
            errors.append({"id": row["id"], "expected": row["expected"], "observed": flags})
    print(json.dumps({"cases": len(cases), "exact_matches": len(cases) - len(errors),
                      "mismatches": errors}, ensure_ascii=False))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
