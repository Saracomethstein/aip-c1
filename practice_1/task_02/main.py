def leap_year(year):
    return year % 400 == 0 or (year % 4 == 0 and year % 100 != 0)


def main():
    year = int(input())
    print(leap_year(year))


if __name__ == "__main__":
    main()
