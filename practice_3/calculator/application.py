import csv

from practice_3.calculator.batch import process_batch, read_batch
from practice_3.calculator.chain import OperationChain
from practice_3.calculator.history import History


class Calculator:
    def __init__(self, journal=None):
        self.history = History()
        self.journal = journal
        self.chain = OperationChain(self.calculate)
        self.journal_errors = []

    def calculate(self, command, values):
        result = self.history.calculate(command, values)
        if result != "error" and self.journal is not None:
            try:
                self.journal.append(command, values, result)
            except (OSError, ValueError, csv.Error) as error:
                self.journal_errors.append(str(error))
        return result

    def process_batch(self, items):
        return process_batch(items, self.calculate)

    def read_batch(self, source):
        return read_batch(source, self.calculate)
