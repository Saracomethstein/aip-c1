def season(month):
    if month in (12, 1, 2):
        return "зима"
    if month in (3, 4, 5):
        return "весна"
    if month in (6, 7, 8):
        return "лето"
    if month in (9, 10, 11):
        return "осень"
    return "Неверный номер месяца"


def main():
    month = int(input())
    print(season(month))


if __name__ == "__main__":
    main()
