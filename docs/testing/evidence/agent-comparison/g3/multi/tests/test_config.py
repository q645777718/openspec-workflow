import unittest

from src.config import parse_kv


class ParseKvTests(unittest.TestCase):
    def test_parses_basic_pairs(self):
        self.assertEqual(parse_kv("a=1; b=2"), {"a": "1", "b": "2"})

    def test_trims_spaces_around_keys_and_values(self):
        self.assertEqual(
            parse_kv("  a = 1 ;\tb = 2\t; c= 3  "),
            {"a": "1", "b": "2", "c": "3"},
        )

    def test_skips_empty_segments(self):
        self.assertEqual(parse_kv(";a=1;;  ; b=2;"), {"a": "1", "b": "2"})

    def test_empty_input_returns_empty_dict(self):
        self.assertEqual(parse_kv(""), {})
        self.assertEqual(parse_kv("   "), {})
        self.assertEqual(parse_kv(";;"), {})

    def test_missing_equals_raises_value_error_with_exact_message(self):
        for text in ("a=1; broken", "broken", "  broken  "):
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as ctx:
                    parse_kv(text)
                self.assertEqual(str(ctx.exception), "bad pair")

    def test_duplicate_keys_use_last_value(self):
        self.assertEqual(parse_kv("a=1; b=2; a=3"), {"a": "3", "b": "2"})
        self.assertEqual(parse_kv(" a = 1 ; a = 2 "), {"a": "2"})

    def test_non_string_raises_type_error(self):
        for value in (None, 123, 1.5, b"a=1", ["a=1"], {"a": "1"}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError) as ctx:
                    parse_kv(value)
                self.assertEqual(str(ctx.exception), "string required")


if __name__ == "__main__":
    unittest.main()
