"""Streaming evaluation and reproducible aggregate metrics."""
import json
from collections import Counter
from dataclasses import dataclass, field
from . import evaluate

@dataclass
class BatchSummary:
    total: int = 0
    passed: int = 0
    flags: Counter = field(default_factory=Counter)
    dialects: Counter = field(default_factory=Counter)

    def add(self, result):
        self.total += 1
        self.passed += int(result["passed"])
        self.flags.update(result["flags"])
        self.dialects.update([result["dialect"]])

    def to_dict(self):
        return {"total": self.total, "passed": self.passed,
                "pass_rate": self.passed / self.total if self.total else None,
                "flags": dict(self.flags), "dialects": dict(self.dialects)}

def audit_lines(lines):
    """Yield evaluated records; reject malformed input with line context."""
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError("Expected JSON object")
            result = evaluate(row["response"], row.get("dialect", "msa"))
            yield {"id": row.get("id", number), **result}
        except (ValueError, TypeError, KeyError) as exc:
            raise ValueError(f"Line {number}: {exc}") from exc

def summarize(results):
    summary = BatchSummary()
    for result in results:
        summary.add(result)
    return summary.to_dict()
