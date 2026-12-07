from practice_3.calculator import semestr_task as core


class OperationChain:
    def __init__(self, calculate=core.calculate):
        self._calculate = calculate
        self._current = None

    @property
    def active(self):
        return self._current is not None

    @property
    def current(self):
        return None if self._current is None else self._current.copy()

    def start(self, values):
        if not core.valid_number(values):
            return "error"
        self._current = values.copy()
        return self.current

    def stop(self):
        self._current = None

    def apply(self, command, operand):
        if not self.active or not core.valid_number(operand):
            return "error"

        result = self._calculate(command, self._current + operand)
        if result != "error":
            self._current = result.copy()
        return result
