import unittest

from src.textutil import initials, lower


class InitialsTest(unittest.TestCase):
    def test_multiple_words(self):
        self.assertEqual(initials("ada lovelace"), "AL")

    def test_already_uppercase(self):
        self.assertEqual(initials("Grace Brewster Hopper"), "GBH")

    def test_ignores_extra_whitespace(self):
        self.assertEqual(initials("  alan   turing  "), "AT")

    def test_tabs_and_newlines_are_whitespace(self):
        self.assertEqual(initials("john\tronald\nreuel"), "JRR")

    def test_single_word(self):
        self.assertEqual(initials("plato"), "P")

    def test_empty_string(self):
        self.assertEqual(initials(""), "")

    def test_whitespace_only(self):
        self.assertEqual(initials(" \t\n\r\v\f "), "")

    def test_non_str_raises_type_error(self):
        for bad in (None, 42, 3.14, ["a"], b"bytes", ("a",)):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError) as ctx:
                    initials(bad)
                self.assertEqual(str(ctx.exception), "string required")


class ExistingBehaviourTest(unittest.TestCase):
    def test_lower_still_works(self):
        self.assertEqual(lower("ABC"), "abc")


if __name__ == "__main__":
    unittest.main()
