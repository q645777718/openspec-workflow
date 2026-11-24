"""Tests for ``src.mathutil.safe_div``.

Contract under test (from TASK.md):

* ``safe_div(a, b)`` returns ``a / b`` as a ``float``.
* ``b == 0`` raises ``ValueError("division by zero")``.
* ``a`` or ``b`` not ``int`` / ``float`` raises ``TypeError("numbers required")``.

The suite uses only the standard library so it runs without third-party
packages; the ``unittest`` cases are also collectable by pytest.
"""

import unittest

from src.mathutil import safe_div

DIVISION_BY_ZERO = "division by zero"
NUMBERS_REQUIRED = "numbers required"


class SafeDivResultTests(unittest.TestCase):
    """Happy path: numeric inputs produce the correct float quotient."""

    def test_known_quotients(self):
        cases = [
            (6, 3, 2.0),
            (7, 2, 3.5),
            (5, 2, 2.5),
            (2, 4, 0.5),
            (-6, 3, -2.0),
            (6, -3, -2.0),
            (-7, -2, 3.5),
            (0, 5, 0.0),
            (0.0, 5.0, 0.0),
            (1.5, 0.5, 3.0),
            (2.5, 2, 1.25),
            (10**20, 4, 2.5e19),
        ]
        for a, b, expected in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(safe_div(a, b), expected)

    def test_result_is_float_for_int_inputs(self):
        for a, b in [(6, 3), (2, 4), (0, 5), (-9, 3)]:
            with self.subTest(a=a, b=b):
                result = safe_div(a, b)
                self.assertIsInstance(result, float)
                self.assertNotIsInstance(result, bool)

    def test_result_is_float_for_float_inputs(self):
        with self.subTest("float inputs"):
            self.assertIsInstance(safe_div(3.0, 2.0), float)

    def test_result_matches_python_division(self):
        cases = [(1, 3), (22, 7), (0.1, 0.3), (-1, 7), (1e-9, 3)]
        for a, b in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(safe_div(a, b), a / b)

    def test_integer_like_division_still_returns_float(self):
        # Regression guard against integer division: 4/2 must be 2.0, not 2.
        result = safe_div(4, 2)
        self.assertEqual(result, 2.0)
        self.assertIsInstance(result, float)


class SafeDivZeroDenominatorTests(unittest.TestCase):
    """``b == 0`` must raise ``ValueError("division by zero")``."""

    def test_zero_int_denominator(self):
        with self.assertRaises(ValueError) as ctx:
            safe_div(1, 0)
        self.assertEqual(str(ctx.exception), DIVISION_BY_ZERO)

    def test_zero_float_denominator(self):
        with self.assertRaises(ValueError) as ctx:
            safe_div(1.0, 0.0)
        self.assertEqual(str(ctx.exception), DIVISION_BY_ZERO)

    def test_zero_denominator_with_zero_numerator(self):
        with self.assertRaises(ValueError) as ctx:
            safe_div(0, 0)
        self.assertEqual(str(ctx.exception), DIVISION_BY_ZERO)

    def test_zero_denominator_with_negative_numerator(self):
        with self.assertRaises(ValueError) as ctx:
            safe_div(-5, 0)
        self.assertEqual(str(ctx.exception), DIVISION_BY_ZERO)

    def test_zero_numerator_is_allowed(self):
        # Only a zero *denominator* is an error.
        self.assertEqual(safe_div(0, 3), 0.0)
        self.assertEqual(safe_div(0.0, -2), 0.0)


class SafeDivInvalidTypeTests(unittest.TestCase):
    """Non-``int`` / non-``float`` operands raise ``TypeError``."""

    INVALID_VALUES = ["1", "2.5", None, [1], (1,), {"a": 1}, {1}, complex(1, 2)]

    def test_invalid_numerator(self):
        for bad in self.INVALID_VALUES:
            with self.subTest(a=bad):
                with self.assertRaises(TypeError) as ctx:
                    safe_div(bad, 2)
                self.assertEqual(str(ctx.exception), NUMBERS_REQUIRED)

    def test_invalid_denominator(self):
        for bad in self.INVALID_VALUES:
            with self.subTest(b=bad):
                with self.assertRaises(TypeError) as ctx:
                    safe_div(2, bad)
                self.assertEqual(str(ctx.exception), NUMBERS_REQUIRED)

    def test_invalid_type_error_is_not_value_error(self):
        # A non-numeric operand is a type error, never the zero-denominator error.
        with self.assertRaises(TypeError):
            safe_div("nope", 2)
        with self.assertRaises(TypeError):
            safe_div(2, "nope")


if __name__ == "__main__":
    unittest.main()
