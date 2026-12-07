from collections import deque
from dataclasses import dataclass

from practice_3.calculator import semestr_task as core


@dataclass(frozen=True)
class HistoryEntry:
    command: str
    values: tuple
    result: tuple


class History:
    def __init__(self):
        self._entries = deque(maxlen=10)

    @property
    def entries(self):
        return tuple(self._entries)

    def calculate(self, command, values):
        result = core.calculate(command, values)
        if result != "error":
            self._entries.append(HistoryEntry(command, tuple(values), tuple(result)))
        return result

    def clear(self):
        self._entries.clear()
