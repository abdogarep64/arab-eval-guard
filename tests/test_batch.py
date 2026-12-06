import unittest
from arab_eval_guard.batch import audit_lines, summarize

class BatchTests(unittest.TestCase):
    def test_empty(self):
        self.assertIsNone(summarize([])["pass_rate"])

    def test_mixed(self):
        rows = ['{"response":"مرحبا"}', '{"response":""}']
        result = summarize(audit_lines(rows))
        self.assertEqual(result["total"], 2)
        self.assertEqual(result["pass_rate"], 0.5)
        self.assertEqual(result["flags"]["NO_ARABIC"], 1)

    def test_bad_json(self):
        with self.assertRaisesRegex(ValueError, "Line 2"):
            list(audit_lines(["", "{"]))

    def test_non_object(self):
        with self.assertRaises(ValueError):
            list(audit_lines(["[]"]))

    def test_missing_response(self):
        with self.assertRaises(ValueError):
            list(audit_lines(["{}"]))
