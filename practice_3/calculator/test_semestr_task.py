import contextlib
import io
import math
import random
import unittest
from unittest.mock import patch

from practice_3.calculator import semestr_task as calculator
from practice_3.calculator import cli


class CalculatorTests(unittest.TestCase):
    def assert_numbers_close(self, actual, expected):
        self.assertIs(type(actual), list)
        self.assertEqual(len(actual), 2)
        for actual_part, expected_part in zip(actual, expected):
            self.assertTrue(
                math.isclose(actual_part, expected_part, rel_tol=1e-9, abs_tol=1e-9),
                f"{actual} != {expected}",
            )

    def run_interface(self, lines):
        output = io.StringIO()
        with patch("builtins.input", side_effect=lines):
            with contextlib.redirect_stdout(output):
                cli.main(["--no-journal"])
        return output.getvalue()

    def test_summa(self):
        self.assert_numbers_close(calculator.summa([5, 3, 6, 9]), [11, 12])

    def test_raznost(self):
        self.assert_numbers_close(calculator.raznost([1, 2, 3, 4]), [-2, -2])

    def test_multi(self):
        self.assert_numbers_close(calculator.multi([1, 2, 3, 4]), [-5, 10])

    def test_divide(self):
        self.assert_numbers_close(calculator.divide([1, 2, 3, 4]), [0.44, 0.08])

    def test_zero_divisor(self):
        self.assertEqual(calculator.divide([1, 2, 0, 0]), "error")

    def test_small_divisor(self):
        self.assertEqual(calculator.divide([1, 2, 1e-7, 0]), "error")

    def test_allowed_divisor_boundary(self):
        self.assert_numbers_close(calculator.divide([1, 2, 1e-6, 0]), [1e6, 2e6])

    def test_wrong_container(self):
        for operation in calculator.OPERATIONS.values():
            for values in (None, (1, 2, 3, 4), "1234", {1, 2, 3, 4}):
                with self.subTest(operation=operation.__name__, values=values):
                    self.assertEqual(operation(values), "error")

    def test_wrong_length(self):
        for operation in calculator.OPERATIONS.values():
            for values in ([], [1, 2, 3], [1, 2, 3, 4, 5]):
                with self.subTest(operation=operation.__name__, values=values):
                    self.assertEqual(operation(values), "error")

    def test_bool_is_rejected(self):
        self.check_invalid_component(True)
        self.check_invalid_component(False)

    def test_string_is_rejected(self):
        self.check_invalid_component("1")

    def test_nan_is_rejected(self):
        self.check_invalid_component(float("nan"))

    def test_infinity_is_rejected(self):
        self.check_invalid_component(float("inf"))
        self.check_invalid_component(float("-inf"))

    def test_out_of_range(self):
        self.check_invalid_component(1_000_001)
        self.check_invalid_component(-1_000_001)
        self.check_invalid_component(10 ** 400)

    def check_invalid_component(self, component):
        for operation in calculator.OPERATIONS.values():
            for position in range(4):
                values = [1, 2, 3, 4]
                values[position] = component
                with self.subTest(operation=operation.__name__, position=position):
                    self.assertEqual(operation(values), "error")

    def test_allowed_component_boundaries(self):
        values = [1_000_000, -1_000_000, -1_000_000, 1_000_000]
        self.assert_numbers_close(calculator.summa(values), [0, 0])
        self.assert_numbers_close(calculator.multi(values), [0, 2e12])

    def test_input_is_unchanged(self):
        for operation in calculator.OPERATIONS.values():
            values = [1, 2, 3, 4]
            result = operation(values)
            self.assertEqual(values, [1, 2, 3, 4])
            self.assertIsNot(result, values)

    def test_core_does_not_read_or_print(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=AssertionError("Unexpected input")):
            with contextlib.redirect_stdout(output):
                for operation in calculator.OPERATIONS.values():
                    operation([1, 2, 3, 4])
                    operation([True, 2, 3, 4])
        self.assertEqual(output.getvalue(), "")

    def test_no_rounding(self):
        self.assert_numbers_close(calculator.divide([1, 0, 3, 0]), [1 / 3, 0])

    def test_conjugate(self):
        values = [3, 4]
        result = calculator.conj(values)
        self.assert_numbers_close(result, [3, -4])
        self.assertEqual(values, [3, 4])
        self.assertIsNot(result, values)

    def test_conjugate_invalid_input(self):
        for values in (None, (1, 2), [1], [1, 2, 3], [True, 2], ["1", 2], [float("nan"), 0], [1e7, 0]):
            with self.subTest(values=values):
                self.assertEqual(calculator.conj(values), "error")

    def test_conjugate_twice(self):
        values = [-1_000_000, 1_000_000]
        self.assertEqual(calculator.conj(calculator.conj(values)), values)

    def test_random_pairs_against_complex(self):
        generator = random.Random(42)
        for _ in range(100):
            values = [generator.uniform(-100, 100) for _ in range(4)]
            first = complex(values[0], values[1])
            second = complex(values[2], values[3])
            expected_results = [first + second, first - second, first * second, first / second]
            for operation, expected in zip(calculator.OPERATIONS.values(), expected_results):
                with self.subTest(operation=operation.__name__, values=values):
                    self.assert_numbers_close(operation(values), [expected.real, expected.imag])

    def test_interface_success_and_quit(self):
        output = self.run_interface(["add", "5 3 6 9", "quit"])
        self.assertIn("11.00 + 12.00i", output)

    def test_interface_unknown_command(self):
        output = self.run_interface(["wrong", "quit"])
        self.assertIn("Неизвестная команда", output)

    def test_interface_repeats_invalid_input(self):
        output = self.run_interface(["add", "abc", "1 2 3", "nan 2 3 4", "1 2 3 4", "quit"])
        self.assertIn("Нужно ввести четыре числа", output)
        self.assertIn("Нужны четыре конечных числа", output)
        self.assertIn("4.00 + 6.00i", output)

    def test_interface_recovers_after_zero_division(self):
        output = self.run_interface(["div", "1 2 0 0", "mul", "1 2 3 4", "quit"])
        self.assertIn("Ошибка", output)
        self.assertIn("-5.00 + 10.00i", output)

    def test_interface_end_of_input(self):
        self.run_interface([EOFError])
        self.run_interface(["add", EOFError])


if __name__ == "__main__":
    unittest.main()
