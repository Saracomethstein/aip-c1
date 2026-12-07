import math

from practice_3.calculator import semestr_task as core


def polar(values):
    if not core.valid_number(values):
        return "error"

    real, imaginary = values
    radius = math.hypot(real, imaginary)
    angle = None if radius == 0 else math.atan2(imaginary, real)
    return [radius, angle]
