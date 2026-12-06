import unittest
from arab_eval_guard import evaluate, normalize
from arab_eval_guard.orthography import arabic_tokens, prose_only
from arab_eval_guard.evaluator import unbalanced_bidi


class Rules(unittest.TestCase):
    def test_ligatures(self):
        self.assertEqual(normalize("ﻷَهْلِ ٱلْمَدِينَةِ"), "لاهل المدينه")

    def test_nonletters(self):
        self.assertEqual(arabic_tokens("؟ ١٢٣، س"), ["س"])

    def test_aliases(self):
        for name, alias in [("egyptian", "arz"), ("gulf", "afb"), ("levantine", "apc"), ("msa", "arb")]:
            with self.subTest(alias=alias):
                self.assertEqual(evaluate("شكرا", alias), evaluate("شكرا", name))

    def test_escaped_prose_kept(self):
        self.assertIn("UNEXPECTED_SCRIPT", evaluate("العرض\n~~~py\nвызов\n~~~\nПример")["flags"])

    def test_longer_fence_and_nested_shorter_fence(self):
        self.assertEqual(prose_only("نص\n````\n```\n示例\n````\nبعد"), "نص\nبعد")

    def test_unclosed_fence(self):
        self.assertEqual(prose_only("بداية\n~~~\nforeign code"), "بداية")

    def test_technical_spans(self):
        for sample in ["`abc def`", "``cd `repo` now``", "/opt/test/file", "C:\\temp\\files", "https://example.com/filename"]:
            with self.subTest(sample=sample):
                self.assertEqual(evaluate("نص " + sample)["latin_ratio"], 0)

    def test_phrase(self):
        result = evaluate("تجدر الإشارة إلى القرار", "egyptian")
        self.assertIn("POSSIBLE_DIALECT_DRIFT", result["flags"])
        self.assertIn("تجدر الاشاره", result["markers"]["msa"])

    def test_proclitic_match(self):
        self.assertIn("مفيش", evaluate("والمفيش", "egyptian")["markers"]["egyptian"])

    def test_repeated_single_marker(self):
        result = evaluate("دلوقتي دلوقتي دلوقتي", "msa")
        self.assertEqual(result["marker_counts"]["egyptian"], 3)
        self.assertEqual(result["marker_weights"]["egyptian"], 1)
        self.assertNotIn("POSSIBLE_DIALECT_DRIFT", result["flags"])

    def test_script_cases(self):
        for text in ["مرحبا 漢", "مرحبا あ", "مرحبا Б"]:
            self.assertIn("UNEXPECTED_SCRIPT", evaluate(text)["flags"])

    def test_bidi_balance(self):
        for s in ["مرحبا", "\u2067ا\u2069", "\u202bا\u202c", "\u2067\u202aس\u2069"]:
            self.assertFalse(unbalanced_bidi(s))

    def test_bidi_mismatch(self):
        for s in ["س\u2069", "س\u202c", "\u2066س", "\u2066س\u202c", "\u202aس\nص\u202c"]:
            self.assertTrue(unbalanced_bidi(s))

    def test_text_type(self):
        with self.assertRaises(TypeError):
            evaluate(None)

    def test_literal_markdown(self):
        self.assertIn("LATIN_RATIO", evaluate("مرحبا `unfinished English span")["flags"])

    def test_long_fenced_program(self):
        prose = "استخدم المثال التالي"
        self.assertEqual(evaluate(prose + "\n```python\n" + "print('hello')\n"*30 + "```"), evaluate(prose))
