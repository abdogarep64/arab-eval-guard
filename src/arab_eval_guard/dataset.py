"""JSON Lines validation and ID-aligned comparisons."""
from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from .batch import summarize as batch_summary
from .evaluator import Result, evaluate
from .lexicons import dialect_name


@dataclass(frozen=True)
class Record:
    id: str | int
    dialect: str
    response: str


def parse_record(item: object, line: int, require_id: bool) -> Record:
    if not isinstance(item, dict):
        raise ValueError("expected a JSON object")
    if not isinstance(item.get("response"), str):
        raise ValueError("response must be a string")
    if require_id and "id" not in item:
        raise ValueError("comparison requires an explicit id")
    key = item.get("id", line)
    if type(key) not in (int, str) or (isinstance(key, str) and not key.strip()):
        raise ValueError("id must be a nonempty string or an integer")
    target = dialect_name(item.get("dialect", item.get("target_dialect", "msa")))
    if "target_dialect" in item and dialect_name(item["target_dialect"]) != target:
        raise ValueError("dialect and target_dialect disagree")
    return Record(key, target, item["response"])


def read_records(path: Path, *, require_id: bool = False) -> Iterator[Record]:
    seen = set()
    with path.open("rb") as stream:
        for number, raw in enumerate(stream, 1):
            try:
                line = raw.decode("utf-8-sig" if number == 1 else "utf-8")
                if not line.strip():
                    continue
                row = parse_record(json.loads(line), number, require_id)
                if row.id in seen:
                    raise ValueError(f"duplicate id {row.id!r}")
            except (ValueError, RecursionError) as exc:
                raise ValueError(f"{path}:{number}: {exc}") from exc
            seen.add(row.id)
            yield row
    if not seen:
        raise ValueError(f"{path}: empty dataset")


def audit(path: Path, *, require_id: bool = False) -> Iterator[tuple[str | int, Result]]:
    for row in read_records(path, require_id=require_id):
        yield row.id, evaluate(row.response, row.dialect)


def summarize(results: list[dict]) -> dict:
    aggregate = batch_summary(results)
    return {"samples": aggregate["total"], "passed": aggregate["passed"],
            "mean_score": round(sum(r["score"] for r in results) / len(results), 2),
            "flag_counts": dict(sorted(aggregate["flags"].items())), "results": results}


def compare(baseline: Path, candidate: Path) -> dict:
    old = dict(audit(baseline, require_id=True))
    new = dict(audit(candidate, require_id=True))
    if old.keys() != new.keys():
        raise ValueError(f"unpaired IDs: {len(old.keys() - new.keys())} missing, "
                         f"{len(new.keys() - old.keys())} added")
    deltas = defaultdict(list)
    outcomes = {"wins": 0, "losses": 0, "ties": 0}
    rows = []
    for key, before in old.items():
        after = new[key]
        if before["dialect"] != after["dialect"]:
            raise ValueError(f"target dialect changed for id {key!r}")
        delta = after["score"] - before["score"]
        outcome = "wins" if delta > 0 else "losses" if delta < 0 else "ties"
        outcomes[outcome] += 1
        deltas[before["dialect"]].append(delta)
        rows.append({"id": key, "dialect": before["dialect"], "baseline": before["score"],
                     "candidate": after["score"], "delta": delta,
                     "added_flags": sorted(set(after["flags"]) - set(before["flags"])),
                     "removed_flags": sorted(set(before["flags"]) - set(after["flags"]))})
    return {**outcomes, "pairs": len(old), "mean_delta_by_dialect":
            {d: round(sum(ds) / len(ds), 2) for d, ds in sorted(deltas.items())}, "results": rows}
