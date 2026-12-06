import unittest
from arab_eval_guard import evaluate, normalize
class Tests(unittest.TestCase):
    def test_clean(self): self.assertTrue(evaluate('دلوقتي عايز اعرف ازاي','egyptian')['passed'])
    def test_drift(self): self.assertIn('POSSIBLE_DIALECT_DRIFT',evaluate('ينبغي حيث سوف','egyptian')['flags'])
    def test_script(self): self.assertIn('UNEXPECTED_SCRIPT',evaluate('مرحبا 你好')['flags'])
    def test_code(self): self.assertTrue(evaluate('مرحبا `你好`')['passed'])
    def test_empty(self): self.assertIn('NO_ARABIC',evaluate('')['flags'])
    def test_repeat(self): self.assertIn('REPETITION',evaluate('مرحبا بكم جميعا '*6)['flags'])
    def test_normalize(self): self.assertEqual(normalize('أَهْلاً'),'اهلا')
    def test_invalid(self):
        with self.assertRaises(ValueError): evaluate('مرحبا','invalid')
