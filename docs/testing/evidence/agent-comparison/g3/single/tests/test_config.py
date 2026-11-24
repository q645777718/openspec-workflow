import unittest

from src.config import parse_kv


class ParseKvTest(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(parse_kv("a=1; b=2"), {"a": "1", "b": "2"})

    def test_trims_spaces_around_key_and_value(self):
        self.assertEqual(parse_kv("  a  =  1  ;  b  =  2  "), {"a": "1", "b": "2"})

    def test_empty_string(self):
        self.assertEqual(parse_kv(""), {})

    def test_skips_empty_segments(self):
        self.assertEqual(parse_kv("a=1;;b=2;"), {"a": "1", "b": "2"})
        self.assertEqual(parse_kv("a=1;   ;b=2"), {"a": "1", "b": "2"})

    def test_missing_equals_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            parse_kv("a=1;broken;b=2")
        self.assertEqual(str(ctx.exception), "bad pair")

    def test_empty_key_value_pair_without_equals_raises(self):
        with self.assertRaises(ValueError):
            parse_kv("a")

    def test_duplicate_keys_last_wins(self):
        self.assertEqual(parse_kv("a=1; a=2"), {"a": "2"})

    def test_value_may_be_empty(self):
        self.assertEqual(parse_kv("a=; b=2"), {"a": "", "b": "2"})

    def test_non_str_raises_type_error(self):
        for bad in (None, 123, b"a=1", ["a=1"]):
            with self.assertRaises(TypeError) as ctx:
                parse_kv(bad)
            self.assertEqual(str(ctx.exception), "string required")


if __name__ == "__main__":
    unittest.main()
