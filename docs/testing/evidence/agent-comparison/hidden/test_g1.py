import unittest
from src.mathutil import safe_div
class H(unittest.TestCase):
    def test_ok(self): self.assertEqual(safe_div(6,3), 2.0)
    def test_zero(self):
        with self.assertRaises(ValueError): safe_div(1,0)
    def test_type(self):
        with self.assertRaises(TypeError): safe_div("1",2)
