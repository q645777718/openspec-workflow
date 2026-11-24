import unittest

from src.mathutil import safe_div


class TestSafeDiv(unittest.TestCase):
    def test_divides_two_integers_as_float(self):
        result = safe_div(6, 2)
        self.assertEqual(result, 3.0)
        self.assertIsInstance(result, float)

    def test_divides_two_floats(self):
        self.assertAlmostEqual(safe_div(1.5, 0.5), 3.0)

    def test_mixed_numeric_types(self):
        self.assertEqual(safe_div(1, 2.0), 0.5)
        self.assertEqual(safe_div(2.0, 4), 0.5)

    def test_negative_values(self):
        self.assertEqual(safe_div(-9, 3), -3.0)
        self.assertEqual(safe_div(7, -2), -3.5)

    def test_zero_divisor_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            safe_div(1, 0)
        self.assertEqual(str(ctx.exception), "division by zero")

    def test_zero_over_zero_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            safe_div(0, 0)
        self.assertEqual(str(ctx.exception), "division by zero")

    def test_zero_float_divisor_raises_value_error(self):
        with self.assertRaises(ValueError):
            safe_div(1.0, 0.0)

    def test_zero_numerator_is_allowed(self):
        self.assertEqual(safe_div(0, 5), 0.0)

    def test_non_numeric_numerator_raises_type_error(self):
        with self.assertRaises(TypeError) as ctx:
            safe_div("1", 2)
        self.assertEqual(str(ctx.exception), "numbers required")

    def test_non_numeric_divisor_raises_type_error(self):
        with self.assertRaises(TypeError) as ctx:
            safe_div(1, "2")
        self.assertEqual(str(ctx.exception), "numbers required")

    def test_none_arguments_raise_type_error(self):
        with self.assertRaises(TypeError):
            safe_div(None, 1)
        with self.assertRaises(TypeError):
            safe_div(1, None)

    def test_complex_and_list_arguments_raise_type_error(self):
        with self.assertRaises(TypeError):
            safe_div(1 + 2j, 2)
        with self.assertRaises(TypeError):
            safe_div([1], 2)


if __name__ == "__main__":
    unittest.main()
