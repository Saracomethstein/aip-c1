from math import sqrt


def square(side):
    perimeter = 4 * side
    area = side ** 2
    diagonal = side * sqrt(2)
    return perimeter, area, diagonal


def main():
    side = float(input())
    print(square(side))


if __name__ == "__main__":
    main()
