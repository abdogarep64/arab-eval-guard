import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from arab_eval_guard.cli import main
from arab_eval_guard.dataset import compare, read_records


class Datasets(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.clean = {"id":"a", "dialect":"egyptian", "response":"دلوقتي عايز أقدم الطلب"}
        self.drift = {**self.clean, "response":"ينبغي حيث سوف"}
        self.baseline = self.save("before", [self.clean])
        self.candidate = self.save("after", [self.drift])

    def save(self, name, rows):
        path = self.root / name
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        return path

    def cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = main(list(map(str, args)))
        return status, out.getvalue()

    def test_old_cli(self):
        code, out = self.cli(self.candidate)
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["id"], "a")

    def test_json_report(self):
        code, out = self.cli("evaluate", self.baseline, "--format", "json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["mean_score"], 100)

    def test_markdown_evaluate(self):
        self.assertIn("Passed 0 of 1", self.cli("evaluate", self.candidate, "--format", "markdown")[1])

    def test_compare_gate(self):
        code, out = self.cli("compare", self.baseline, self.candidate, "--fail-on-regression")
        self.assertEqual(code, 1)
        payload = json.loads(out)
        self.assertEqual(payload["losses"], 1)
        self.assertEqual(payload["results"][0]["added_flags"], ["POSSIBLE_DIALECT_DRIFT"])
        self.assertEqual(payload["mean_delta_by_dialect"]["egyptian"], -20)

    def test_score_gate_boundary(self):
        self.assertEqual(self.cli("evaluate", self.candidate, "--fail-under", "80")[0], 0)
        self.assertEqual(self.cli("evaluate", self.candidate, "--fail-under", "81")[0], 1)

    def test_invalid_score(self):
        for limit in ["nan", "inf", "-1", "101"]:
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
                self.cli("evaluate", self.baseline, "--fail-under", limit)
            self.assertEqual(cm.exception.code, 2)

    def test_reordered_ids(self):
        rows = [self.clean, {**self.drift, "id":12}]
        result = compare(self.save("one", rows), self.save("two", reversed(rows)))
        self.assertEqual(result["ties"], 2)

    def test_different_id_types(self):
        with self.assertRaisesRegex(ValueError, "unpaired"):
            compare(self.save("one", [{**self.clean, "id":1}]), self.save("two", [{**self.clean, "id":"1"}]))

    def test_different_dialects(self):
        with self.assertRaisesRegex(ValueError, "target dialect changed"):
            compare(self.baseline, self.save("two", [{**self.clean, "dialect":"arb"}]))

    def test_duplicates(self):
        with self.assertRaisesRegex(ValueError, ":2: duplicate id"):
            list(read_records(self.save("duplicate", [self.clean, self.clean])))

    def test_bad_records(self):
        for row in [None, [], {}, {"response":3}, {"response":"", "id":True}, {"response":"", "id":""},
                    {"response":"", "dialect":"other"}, {**self.clean, "target_dialect":"gulf"}]:
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, ":1:"):
                list(read_records(self.save("invalid", [row])))

    def test_empty_file(self):
        with self.assertRaisesRegex(ValueError, "empty dataset"):
            list(read_records(self.save("empty", [])))

    def test_bad_utf8_line(self):
        path = self.root / "mixed"
        path.write_bytes(b'{"response":"ok"}\n\xff\n')
        with self.assertRaisesRegex(ValueError, ":2:"):
            list(read_records(path))

    def test_bom_and_fallback_id(self):
        path = self.root / "bom"
        path.write_text('\n{"response":"صباح الخير","target_dialect":"arb"}', encoding="utf-8-sig")
        self.assertEqual(next(read_records(path)).id, 2)
        with self.assertRaisesRegex(ValueError, "explicit id"):
            compare(path, path)

    def test_missing_file(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            self.cli("validate", self.root / "missing")
        self.assertEqual(cm.exception.code, 2)

    def test_validate(self):
        self.assertEqual(self.cli("validate", self.baseline), (0, '{"valid_records": 1}\n'))

    def test_markdown_compare(self):
        code, out = self.cli("compare", self.candidate, self.baseline, "--format", "markdown")
        self.assertEqual(code, 0)
        self.assertIn("| egyptian | +20.00 |", out)
