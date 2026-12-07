def date(day, month, year):
    if year < 1 or not 1 <= month <= 12:
        return False

    leap = year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)
    february_days = 29 if leap else 28
    days_in_month = [31, february_days, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    return 1 <= day <= days_in_month[month - 1]


def main():
    day, month, year = map(int, input().split())
    print(date(day, month, year))


if __name__ == "__main__":
    main()
