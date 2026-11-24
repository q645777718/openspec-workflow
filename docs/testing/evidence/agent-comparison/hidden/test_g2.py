import unittest
from src.textutil import initials
class H(unittest.TestCase):
    def test_basic(self): self.assertEqual(initials("ada lovelace"), "AL")
    def test_spaces(self): self.assertEqual(initials("  grace   hopper "), "GH")
    def test_empty(self): self.assertEqual(initials("   "), "")
    def test_type(self):
        with self.assertRaises(TypeError): initials(None)
