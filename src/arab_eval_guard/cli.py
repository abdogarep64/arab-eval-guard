"""CLI for streaming audits, validation and paired regression comparisons."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from collections.abc import Sequence

from .dataset import audit, compare, read_records, summarize


def _report(payload: dict, fmt: str) -> None:
    if fmt == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif "pairs" in payload:
        print(f"Compared {payload['pairs']} pairs. Wins {payload['wins']}, "
              f"losses {payload['losses']}, ties {payload['ties']}.\n")
        print("| Dialect | Mean score change |\n|---|---:|")
        for dialect, delta in payload["mean_delta_by_dialect"].items():
            print(f"| {dialect} | {delta:+.2f} |")
    else:
        print(f"Passed {payload['passed']} of {payload['samples']}. "
              f"Mean score {payload['mean_score']:.2f}.\n")
        print("| Flag | Responses |\n|---|---:|")
        for flag, count in payload["flag_counts"].items():
            print(f"| {flag} | {count} |")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit Arabic LLM responses offline")
    commands = parser.add_subparsers(dest="command", required=True)
    single = commands.add_parser("evaluate", help="audit responses in a UTF-8 JSONL file")
    single.add_argument("file", type=Path)
    single.add_argument("--format", choices=("jsonl", "json", "markdown"), default="jsonl")
    single.add_argument("--fail-under", type=float, metavar="SCORE",
                        help="gate on each response's score instead of flag presence")
    check = commands.add_parser("validate", help="validate JSONL without running language checks")
    check.add_argument("file", type=Path)
    paired = commands.add_parser("compare", help="compare two datasets by sample ID")
    paired.add_argument("baseline", type=Path)
    paired.add_argument("candidate", type=Path)
    paired.add_argument("--format", choices=("json", "markdown"), default="json")
    paired.add_argument("--fail-on-regression", action="store_true", help="exit 1 if any score falls")
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] not in commands.choices and not args[0].startswith("-"):
        args.insert(0, "evaluate")
    opts = parser.parse_args(args)
    try:
        if opts.command == "validate":
            print(json.dumps({"valid_records": sum(1 for _ in read_records(opts.file))}))
            return 0
        if opts.command == "compare":
            report = compare(opts.baseline, opts.candidate)
            _report(report, opts.format)
            return int(opts.fail_on_regression and report["losses"] > 0)
        if opts.fail_under is not None and not 0 <= opts.fail_under <= 100:
            parser.error("--fail-under must be a finite number in [0, 100]")
        failed = False
        rows = []
        for key, result in audit(opts.file):
            failed |= (not result["passed"] if opts.fail_under is None else result["score"] < opts.fail_under)
            row = {"id": key, **result}
            if opts.format == "jsonl":
                print(json.dumps(row, ensure_ascii=False))
            else:
                rows.append(row)
        if opts.format != "jsonl":
            _report(summarize(rows), opts.format)
        return int(failed)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Invalid input: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
