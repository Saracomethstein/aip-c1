import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from practice_3.calculator import cli
from practice_3.calculator.application import Calculator
from practice_3.calculator.csv_journal import CsvJournal


class ApplicationTests(unittest.TestCase):
    def run_interface(self, lines, arguments=None):
        output = io.StringIO()
        errors = io.StringIO()
        with patch("builtins.input", side_effect=lines):
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                result = cli.main(["--no-journal"] if arguments is None else arguments)
        return result, output.getvalue(), errors.getvalue()

    def test_all_operation_sources_share_history_and_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            journal = CsvJournal(Path(directory) / "history.csv")
            calculator = Calculator(journal)
            calculator.calculate("add", [1, 2, 3, 4])
            calculator.process_batch([
                {"op": "sub", "values": [1, 2, 3, 4]},
                {"op": "wrong", "values": [1, 2, 3, 4]},
                {"op": "mul", "values": [1, 2, 3, 4]},
            ])
            calculator.chain.start([1, 2])
            calculator.chain.apply("add", [3, 4])
            calculator.chain.apply("div", [0, 0])
            calculator.chain.apply("mul", [1, -1])
            self.assertEqual(calculator.chain.current, [10, 2])
            commands = [entry.command for entry in calculator.history.entries]
            self.assertEqual(commands, ["add", "sub", "mul", "add", "mul"])
            self.assertEqual(journal.summary(), {
                "total": 5, "operations": {"add": 2, "sub": 1, "mul": 2, "div": 0},
            })

    def test_clear_history_keeps_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            journal = CsvJournal(Path(directory) / "history.csv")
            calculator = Calculator(journal)
            calculator.calculate("add", [1, 2, 3, 4])
            calculator.history.clear()
            self.assertEqual(calculator.history.entries, ())
            self.assertEqual(journal.summary()["total"], 1)

    def test_csv_write_error_preserves_chain_and_batch(self):
        with tempfile.TemporaryDirectory() as directory:
            journal = CsvJournal(Path(directory) / "history.csv")
            calculator = Calculator(journal)
            calculator.chain.start([1, 2])
            with patch.object(journal, "append", side_effect=OSError("Нет доступа")):
                self.assertEqual(calculator.chain.apply("add", [3, 4]), [4, 6])
                result = calculator.process_batch([
                    {"op": "sub", "values": [1, 2, 3, 4]},
                    {"op": "mul", "values": [1, 2, 3, 4]},
                ])
            self.assertEqual(calculator.chain.current, [4, 6])
            self.assertEqual([item["result"] for item in result], [[-2, -2], [-5, 10]])
            self.assertEqual(len(calculator.history.entries), 3)
            self.assertEqual(calculator.journal_errors, ["Нет доступа"] * 3)

    def test_unified_interface(self):
        result, output, errors = self.run_interface([
            "add", "1 2 3 4", "history", "chain", "1 2", "add", "3 4",
            "div", "0 0", "mul", "1 -1", "end", "polar", "3 4",
            "conj", "3 4", "check", "stats", "clear", "history", "quit",
        ])
        self.assertEqual(result, 0)
        self.assertIn("1. (1.00 + 2.00i) add (3.00 + 4.00i) = 4.00 + 6.00i", output)
        self.assertIn("Текущее значение не изменилось: 4.00 + 6.00i", output)
        self.assertIn("Результат: 10.00 + 2.00i", output)
        self.assertIn("Модуль: 5.000000", output)
        self.assertIn("Результат: 3.00 - 4.00i", output)
        self.assertEqual(output.count("30/30"), 5)
        self.assertIn("Журнал CSV отключён", output)
        self.assertIn("История пуста", output)
        self.assertEqual(errors, "")

    def test_interactive_batch_joins_history(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "операции.json"
            filename.write_text('[{"op":"add","values":[1,2,3,4]}]', encoding="utf-8")
            _, output, errors = self.run_interface([
                "batch", str(filename), "history", "quit",
            ])
        self.assertIn('"index": 0, "result": [4, 6]', output)
        self.assertIn("1. (1.00 + 2.00i) add (3.00 + 4.00i) = 4.00 + 6.00i", output)
        self.assertEqual(errors, "")

    def test_interactive_batch_error_allows_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "invalid.json"
            filename.write_text("invalid", encoding="utf-8")
            _, output, errors = self.run_interface([
                "batch", str(filename), "add", "1 2 3 4", "quit",
            ])
        self.assertIn("Результат: 4.00 + 6.00i", output)
        self.assertIn("Ошибка", errors)
        self.assertNotIn("Traceback", errors)

    def test_batch_from_stdin_returns_only_json(self):
        with patch("sys.stdin", io.StringIO('[{"op":"sub","values":[1,2,3,4]}]')):
            result, output, errors = self.run_interface([], ["--no-journal", "--batch"])
        self.assertEqual(result, 0)
        self.assertEqual(json.loads(output), [{"index": 0, "result": [-2, -2]}])
        self.assertEqual(errors, "")

    def test_batch_from_file_joins_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "операции.json"
            journal = Path(directory) / "журнал.csv"
            filename.write_text('[{"op":"add","values":[1,2,3,4]}]', encoding="utf-8")
            result, output, errors = self.run_interface([], [
                "--journal", str(journal), "--batch", str(filename),
            ])
            self.assertEqual(CsvJournal(journal).summary()["total"], 1)
        self.assertEqual(result, 0)
        self.assertEqual(json.loads(output), [{"index": 0, "result": [4, 6]}])
        self.assertEqual(errors, "")

    def test_batch_invalid_document(self):
        for text in ("invalid", "{}"):
            with self.subTest(text=text), patch("sys.stdin", io.StringIO(text)):
                result, output, errors = self.run_interface([], ["--no-journal", "--batch"])
                self.assertEqual(result, 1)
                self.assertEqual(output, "")
                self.assertIn("Ошибка чтения JSON", errors)

    def test_csv_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "история операций.csv"
            arguments = ["--journal", str(filename)]
            self.run_interface(["add", "1 2 3 4", "quit"], arguments)
            result, output, errors = self.run_interface([
                "div", "1 2 0 0", "mul", "1 2 3 4", "stats", "quit",
            ], arguments)
            self.assertEqual(CsvJournal(filename).summary()["total"], 2)
        self.assertEqual(result, 0)
        self.assertIn("Всего записей: 1", output)
        self.assertIn("Всего записей: 2", output)
        self.assertEqual(errors, "")

    def test_csv_invalid_header(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "history.csv"
            filename.write_text("invalid header\n", encoding="utf-8")
            result, _, errors = self.run_interface([], ["--journal", str(filename)])
            self.assertEqual(filename.read_text(encoding="utf-8"), "invalid header\n")
        self.assertEqual(result, 1)
        self.assertIn("Ошибка чтения CSV", errors)

    def test_diagnostics_do_not_enter_history(self):
        calculator = Calculator()
        with patch("builtins.input", side_effect=["1 1", "1 2"]):
            with contextlib.redirect_stdout(io.StringIO()):
                cli.execute_command(calculator, "polar")
                cli.execute_command(calculator, "conj")
                cli.execute_command(calculator, "check")
        self.assertEqual(calculator.history.entries, ())

    def test_counterexample_is_printed(self):
        report = {"z + 0 = z": {
            "passed": 0, "total": 1,
            "counterexample": {"z": [1, 2], "w": [3, 4], "actual": [0, 0], "expected": [1, 2]},
        }}
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            cli.show_report(report)
        self.assertIn("Контрпример: z=[1, 2], w=[3, 4]", output.getvalue())

    def test_end_of_input_and_keyboard_interrupt(self):
        for lines in ([EOFError], [KeyboardInterrupt], ["chain", EOFError]):
            with self.subTest(lines=lines):
                result, _, errors = self.run_interface(lines)
                self.assertEqual(result, 0)
                self.assertEqual(errors, "")


if __name__ == "__main__":
    unittest.main()
