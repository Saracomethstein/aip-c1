def arithmetic(first, second, operation):
    if operation == "+":
        return first + second
    if operation == "-":
        return first - second
    if operation == "*":
        return first * second
    if operation == "/":
        if second == 0:
            return "Деление на ноль невозможно"
        return first / second
    return "Неизвестная операция"


def main():
    first = float(input())
    second = float(input())
    operation = input().strip()
    print(arithmetic(first, second, operation))


if __name__ == "__main__":
    main()
