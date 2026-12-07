import math


def valid_components(values, count):
    if type(values) is not list or len(values) != count:
        return False

    for value in values:
        if type(value) not in (int, float):
            return False
        if abs(value) > 1_000_000 or not math.isfinite(value):
            return False

    return True


def valid_values(values):
    return valid_components(values, 4)


def valid_number(values):
    return valid_components(values, 2)


def summa(values):
    if not valid_values(values):
        return "error"

    a, b, c, d = values
    return [a + c, b + d]


def raznost(values):
    if not valid_values(values):
        return "error"

    a, b, c, d = values
    return [a - c, b - d]


def multi(values):
    if not valid_values(values):
        return "error"

    a, b, c, d = values
    return [a * c - b * d, a * d + b * c]


def divide(values):
    if not valid_values(values):
        return "error"

    a, b, c, d = values
    denominator = c * c + d * d
    if denominator < 1e-12:
        return "error"

    return [(a * c + b * d) / denominator, (b * c - a * d) / denominator]


def conj(values):
    if not valid_number(values):
        return "error"

    real, imaginary = values
    return [real, -imaginary]


OPERATIONS = {
    "add": summa,
    "sub": raznost,
    "mul": multi,
    "div": divide,
}


def calculate(command, values):
    if type(command) is not str or command not in OPERATIONS:
        return "error"
    return OPERATIONS[command](values)
