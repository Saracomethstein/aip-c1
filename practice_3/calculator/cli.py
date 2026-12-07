import argparse
import csv
import json
import sys
from pathlib import Path

from practice_3.calculator import semestr_task as core
from practice_3.calculator.application import Calculator
from practice_3.calculator.csv_journal import CsvJournal
from practice_3.calculator.identities import create_report
from practice_3.calculator.polar import polar


def read_components(count):
    names = {2: "два", 4: "четыре"}
    prompt = "Введите a b: " if count == 2 else "Введите a b c d: "
    while True:
        try:
            values = [float(part) for part in input(prompt).split()]
        except ValueError:
            print(f"Нужно ввести {names[count]} числа через пробел.")
            continue

        if core.valid_components(values, count):
            return values
        print(f"Нужны {names[count]} конечных числа от -1000000 до 1000000.")


def format_number(value):
    real, imaginary = value
    sign = "-" if imaginary < 0 else "+"
    return f"{real:.2f} {sign} {abs(imaginary):.2f}i"


def show_help():
    print("Комплексный калькулятор: add, sub, mul, div, quit.")
    print("Дополнения: history, clear, batch, chain, end, polar, stats, check, conj, help.")


def show_history(history):
    if not history.entries:
        print("История пуста.")
        return

    for index, entry in enumerate(history.entries, start=1):
        first = format_number(entry.values[:2])
        second = format_number(entry.values[2:])
        result = format_number(entry.result)
        print(f"{index}. ({first}) {entry.command} ({second}) = {result}")


def show_summary(journal):
    if journal is None:
        print("Журнал CSV отключён.")
        return

    summary = journal.summary()
    print(f"Всего записей: {summary['total']}")
    for command, count in summary["operations"].items():
        print(f"{command}: {count}")


def show_report(report):
    for name, result in report.items():
        print(f"{name}: {result['passed']}/{result['total']}")
        example = result["counterexample"]
        if example is not None:
            print(
                f"Контрпример: z={example['z']}, w={example['w']}, "
                f"получено {example['actual']}, ожидалось {example['expected']}"
            )


def show_journal_errors(calculator):
    for error in calculator.journal_errors:
        print(f"Ошибка записи CSV: {error}", file=sys.stderr)
    calculator.journal_errors.clear()


def execute_command(calculator, command):
    if command in core.OPERATIONS:
        if calculator.chain.active:
            result = calculator.chain.apply(command, read_components(2))
        else:
            result = calculator.calculate(command, read_components(4))

        if result == "error":
            print("Ошибка операции: проверьте пределы компонент и делитель.")
            if calculator.chain.active:
                print("Текущее значение не изменилось:", format_number(calculator.chain.current))
        else:
            print("Результат:", format_number(result))
    elif command == "history":
        show_history(calculator.history)
    elif command == "clear":
        calculator.history.clear()
        print("История очищена.")
    elif command == "batch":
        filename = input("JSON-файл: ").strip()
        with open(filename, encoding="utf-8") as source:
            results = calculator.read_batch(source)
        print(json.dumps(results, ensure_ascii=False, allow_nan=False))
    elif command == "chain":
        calculator.chain.start(read_components(2))
        print("Режим цепочки: после операции вводите только следующий операнд a b.")
        print("Текущее значение:", format_number(calculator.chain.current))
    elif command == "end":
        calculator.chain.stop()
        print("Обычный режим: после операции вводите a b c d.")
    elif command == "polar":
        radius, angle = polar(read_components(2))
        print(f"Модуль: {radius:.6f}")
        print("Аргумент (рад):", "None" if angle is None else f"{angle:.6f}")
    elif command == "stats":
        show_summary(calculator.journal)
    elif command == "check":
        show_report(create_report())
    elif command == "conj":
        print("Результат:", format_number(core.conj(read_components(2))))
    elif command == "help":
        show_help()
    else:
        print("Неизвестная команда. Список команд: help.")


def run_interactive(calculator):
    show_help()
    if calculator.journal is not None:
        show_summary(calculator.journal)

    try:
        while True:
            try:
                command = input("Цепочка: " if calculator.chain.active else "Операция: ")
                command = command.strip().lower()
                if command == "quit":
                    return 0
                execute_command(calculator, command)
            except (OSError, ValueError, csv.Error) as error:
                print(f"Ошибка: {error}", file=sys.stderr)
            finally:
                show_journal_errors(calculator)
    except (EOFError, KeyboardInterrupt):
        print()
        return 0


def run_batch(calculator, filename):
    try:
        if filename == "-":
            results = calculator.read_batch(sys.stdin)
        else:
            with open(filename, encoding="utf-8") as source:
                results = calculator.read_batch(source)
        print(json.dumps(results, ensure_ascii=False, allow_nan=False))
        return 0
    except (OSError, ValueError) as error:
        print(f"Ошибка чтения JSON: {error}", file=sys.stderr)
        return 1
    finally:
        show_journal_errors(calculator)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Комплексный калькулятор со всеми дополнениями")
    parser.add_argument(
        "--journal", default=str(Path(__file__).with_name("history.csv")),
        help="Путь к журналу CSV",
    )
    parser.add_argument("--no-journal", action="store_true", help="Отключить запись CSV")
    parser.add_argument(
        "--batch", nargs="?", const="-", metavar="JSON",
        help="Обработать JSON-файл или стандартный ввод и завершить работу",
    )
    arguments = parser.parse_args(argv)

    try:
        journal = None if arguments.no_journal else CsvJournal(arguments.journal)
        calculator = Calculator(journal)
        if arguments.batch is not None:
            return run_batch(calculator, arguments.batch)
        return run_interactive(calculator)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Ошибка чтения CSV: {error}", file=sys.stderr)
        return 1
