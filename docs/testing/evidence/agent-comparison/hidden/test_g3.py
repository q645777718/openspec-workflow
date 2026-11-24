import unittest
from src.config import parse_kv
class H(unittest.TestCase):
    def test_basic(self): self.assertEqual(parse_kv("a=1; b=2"), {"a":"1","b":"2"})
    def test_spaces(self): self.assertEqual(parse_kv(" a = 1 ; ; b=2 "), {"a":"1","b":"2"})
    def test_dup(self): self.assertEqual(parse_kv("a=1;a=2"), {"a":"2"})
    def test_bad(self):
        with self.assertRaises(ValueError): parse_kv("a")
    def test_type(self):
        with self.assertRaises(TypeError): parse_kv(1)
