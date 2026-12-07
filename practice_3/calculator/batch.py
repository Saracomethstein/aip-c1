import json

from practice_3.calculator import semestr_task as core


def process_batch(items, calculate=core.calculate):
    if type(items) is not list:
        raise ValueError("В JSON должен быть список операций")

    results = []
    for index, item in enumerate(items):
        result = "error"
        if type(item) is dict:
            result = calculate(item.get("op"), item.get("values"))
        results.append({"index": index, "result": result})
    return results


def read_batch(source, calculate=core.calculate):
    return process_batch(json.load(source), calculate)
