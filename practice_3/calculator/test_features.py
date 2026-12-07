import csv
import io
import math
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from practice_3.calculator import identities
from practice_3.calculator.batch import process_batch, read_batch
from practice_3.calculator.chain import OperationChain
from practice_3.calculator.csv_journal import CsvJournal
from practice_3.calculator.history import History
from practice_3.calculator.polar import polar


class FeatureTests(unittest.TestCase):
    def test_history_keeps_last_ten(self):
        history = History()
        for number in range(12):
            history.calculate("add", [number, 0, 1, 0])
        self.assertEqual(len(history.entries), 10)
        self.assertEqual(history.entries[0].values, (2, 0, 1, 0))
        self.assertEqual(history.entries[-1].result, (12, 0))

    def test_history_ignores_errors(self):
        history = History()
        for command, values in (
            ("div", [1, 2, 0, 0]), ("wrong", [1, 2, 3, 4]), ("add", [True, 2, 3, 4]),
        ):
            self.assertEqual(history.calculate(command, values), "error")
        self.assertEqual(history.entries, ())

    def test_history_snapshots_and_clear(self):
        history = History()
        values = [1, 2, 3, 4]
        result = history.calculate("add", values)
        values[0] = 100
        result[0] = 100
        self.assertEqual(history.entries[0].values, (1, 2, 3, 4))
        self.assertEqual(history.entries[0].result, (4, 6))
        history.clear()
        self.assertEqual(history.entries, ())

    def test_json_empty_batch(self):
        self.assertEqual(process_batch([]), [])

    def test_json_independent_records(self):
        items = [
            {"op": "add", "values": [1, 2, 3, 4]},
            {"op": "wrong", "values": [1, 2, 3, 4]},
            {"op": "div", "values": [1, 2, 0, 0]},
            {"op": "mul", "values": [1, 2, 3, 4]},
        ]
        self.assertEqual(process_batch(items), [
            {"index": 0, "result": [4, 6]},
            {"index": 1, "result": "error"},
            {"index": 2, "result": "error"},
            {"index": 3, "result": [-5, 10]},
        ])
        self.assertEqual(items[0]["values"], [1, 2, 3, 4])

    def test_json_malformed_records(self):
        items = [None, 42, [], {}, {"op": []}, {"op": "add"}]
        self.assertTrue(all(item["result"] == "error" for item in process_batch(items)))
        with self.assertRaises(ValueError):
            process_batch({})

    def test_json_stream(self):
        source = io.StringIO('[{"op":"sub","values":[1,2,3,4]}]')
        self.assertEqual(read_batch(source), [{"index": 0, "result": [-2, -2]}])

    def test_chain_two_steps_and_zero_divisor(self):
        chain = OperationChain()
        chain.start([1, 2])
        self.assertEqual(chain.apply("add", [3, 4]), [4, 6])
        self.assertEqual(chain.apply("div", [0, 0]), "error")
        self.assertEqual(chain.current, [4, 6])
        self.assertEqual(chain.apply("mul", [1, -1]), [10, 2])

    def test_chain_snapshots_and_stop(self):
        chain = OperationChain()
        values = [1, 2]
        chain.start(values)
        values[0] = 100
        result = chain.apply("add", [3, 4])
        result[0] = 100
        current = chain.current
        current[0] = 100
        self.assertEqual(chain.current, [4, 6])
        chain.stop()
        self.assertFalse(chain.active)
        self.assertIsNone(chain.current)
        self.assertEqual(chain.apply("add", [1, 2]), "error")

    def test_chain_invalid_input_preserves_state(self):
        chain = OperationChain()
        chain.start([1, 2])
        self.assertEqual(chain.start([True, 2]), "error")
        self.assertEqual(chain.apply("wrong", [3, 4]), "error")
        self.assertEqual(chain.apply("add", (3, 4)), "error")
        self.assertEqual(chain.apply("add", [float("nan"), 4]), "error")
        self.assertEqual(chain.current, [1, 2])

    def test_polar_four_quadrants(self):
        cases = [
            ([1, 1], math.pi / 4), ([-1, 1], 3 * math.pi / 4),
            ([-1, -1], -3 * math.pi / 4), ([1, -1], -math.pi / 4),
        ]
        for values, expected_angle in cases:
            with self.subTest(values=values):
                radius, angle = polar(values)
                self.assertTrue(math.isclose(radius, math.sqrt(2), abs_tol=1e-9))
                self.assertTrue(math.isclose(angle, expected_angle, abs_tol=1e-9))

    def test_polar_zero(self):
        self.assertEqual(polar([0, 0]), [0, None])

    def test_polar_invalid_input(self):
        for values in ([1], (1, 2), [True, 2], [float("inf"), 0], [1e7, 0]):
            with self.subTest(values=values):
                self.assertEqual(polar(values), "error")

    def test_csv_missing_log(self):
        with tempfile.TemporaryDirectory() as directory:
            journal = CsvJournal(Path(directory) / "missing.csv")
            self.assertEqual(journal.summary(), {
                "total": 0, "operations": {"add": 0, "sub": 0, "mul": 0, "div": 0},
            })

    def test_csv_restart_and_unicode_filename(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "история операций.csv"
            journal = CsvJournal(filename)
            journal.append("add", [1, 2, 3, 4], [4, 6])
            journal = CsvJournal(filename)
            self.assertEqual(journal.summary()["total"], 1)
            journal.append("mul", [1, 2, 3, 4], [-5, 10])
            self.assertEqual(journal.summary(), {
                "total": 2, "operations": {"add": 1, "sub": 0, "mul": 1, "div": 0},
            })
            with filename.open(encoding="utf-8", newline="") as source:
                rows = list(csv.DictReader(source))
            self.assertEqual(len(rows), 2)
            self.assertIsNotNone(datetime.fromisoformat(rows[0]["time"]).tzinfo)

    def test_csv_preserves_precision(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "history.csv"
            CsvJournal(filename).append("div", [1, 0, 3, 0], [1 / 3, 0])
            with filename.open(encoding="utf-8", newline="") as source:
                row = next(csv.DictReader(source))
        self.assertEqual(float(row["real"]), 1 / 3)

    def test_csv_invalid_header_preserves_file(self):
        with tempfile.TemporaryDirectory() as directory:
            filename = Path(directory) / "history.csv"
            filename.write_text("invalid header\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                CsvJournal(filename)
            self.assertEqual(filename.read_text(encoding="utf-8"), "invalid header\n")

    def test_identity_pairs_are_deterministic(self):
        pairs = identities.generate_pairs()
        self.assertEqual(len(pairs), 30)
        self.assertEqual(pairs, identities.generate_pairs())
        for first, second in pairs:
            self.assertTrue(all(-10 <= value <= 10 for value in first + second))
            self.assertNotEqual(second, [0, 0])

    def test_identities_pass(self):
        for name, result in identities.create_report().items():
            with self.subTest(name=name):
                self.assertEqual(result, {"passed": 30, "total": 30, "counterexample": None})

    def test_identity_report_contains_counterexample(self):
        with patch.object(identities, "summa", return_value=[100, 100]):
            report = identities.create_report([([1, 2], [3, 4])])
        self.assertEqual(report["z + 0 = z"]["counterexample"], {
            "z": [1, 2], "w": [3, 4], "actual": [100, 100], "expected": [1, 2],
        })


if __name__ == "__main__":
    unittest.main()
