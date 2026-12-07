import csv
from datetime import datetime
from pathlib import Path

from practice_3.calculator import semestr_task as core


FIELDS = ["time", "operation", "a", "b", "c", "d", "real", "imag"]


class CsvJournal:
    def __init__(self, filename):
        self.path = Path(filename)
        self.summary()

    def summary(self):
        summary = {"total": 0, "operations": {command: 0 for command in core.OPERATIONS}}
        if not self.path.exists():
            return summary

        with self.path.open(encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None:
                return summary
            if reader.fieldnames != FIELDS:
                raise ValueError("Неверный заголовок журнала")

            for row in reader:
                command = row.get("operation")
                if command not in core.OPERATIONS:
                    raise ValueError(f"Неизвестная операция в строке {reader.line_num}")
                summary["total"] += 1
                summary["operations"][command] += 1
        return summary

    def append(self, command, values, result):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        write_header = not self.path.exists() or self.path.stat().st_size == 0
        timestamp = datetime.now().astimezone().isoformat(timespec="seconds")

        with self.path.open("a", encoding="utf-8", newline="") as destination:
            writer = csv.writer(destination)
            if write_header:
                writer.writerow(FIELDS)
            writer.writerow([timestamp, command, *values, *result])
