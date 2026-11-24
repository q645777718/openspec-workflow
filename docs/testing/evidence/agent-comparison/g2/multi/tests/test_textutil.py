"""Tests for src.textutil.initials.

Spec:
- split on whitespace
- ignore empty tokens
- uppercase the first letter of each token and join with ""
- empty / whitespace-only input returns ""
- non-str input raises TypeError("string required")
"""

import unittest

from src.textutil import initials


class InitialsTests(unittest.TestCase):
    # --- basic behavior -------------------------------------------------
    def test_single_token(self):
        self.assertEqual(initials("John"), "J")

    def test_two_tokens(self):
        self.assertEqual(initials("John Ronald"), "JR")

    def test_three_tokens(self):
        self.assertEqual(initials("john ronald tolkien"), "JRT")

    def test_uppercases_lowercase_first_letters(self):
        self.assertEqual(initials("ada lovelace"), "AL")

    def test_already_uppercase_is_preserved(self):
        self.assertEqual(initials("ADA LOVELACE"), "AL")

    def test_only_first_letter_of_each_token_is_used(self):
        # Guards against returning whole words or more than one letter per token.
        self.assertEqual(initials("john ronald"), "JR")

    def test_result_is_a_str(self):
        self.assertIsInstance(initials("John Ronald"), str)

    # --- whitespace handling --------------------------------------------
    def test_leading_and_trailing_whitespace_ignored(self):
        self.assertEqual(initials("  john ronald  "), "JR")

    def test_multiple_spaces_between_tokens_ignored(self):
        self.assertEqual(initials("john   ronald"), "JR")

    def test_tabs_and_newlines_are_whitespace(self):
        self.assertEqual(initials("\tjohn\nronald\r\n"), "JR")

    def test_mixed_whitespace_between_tokens(self):
        self.assertEqual(initials("john \t\n ronald"), "JR")

    def test_empty_string_returns_empty_string(self):
        self.assertEqual(initials(""), "")

    def test_whitespace_only_returns_empty_string(self):
        self.assertEqual(initials("   "), "")

    def test_mixed_whitespace_only_returns_empty_string(self):
        self.assertEqual(initials(" \t\n\r "), "")

    # --- non-str input ---------------------------------------------------
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError) as ctx:
            initials(None)
        self.assertEqual(str(ctx.exception), "string required")

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError) as ctx:
            initials(123)
        self.assertEqual(str(ctx.exception), "string required")

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError) as ctx:
            initials(1.5)
        self.assertEqual(str(ctx.exception), "string required")

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError) as ctx:
            initials(["john", "ronald"])
        self.assertEqual(str(ctx.exception), "string required")

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError) as ctx:
            initials(b"john ronald")
        self.assertEqual(str(ctx.exception), "string required")

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError) as ctx:
            initials(True)
        self.assertEqual(str(ctx.exception), "string required")


if __name__ == "__main__":
    unittest.main()
