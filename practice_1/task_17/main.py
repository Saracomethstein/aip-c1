def digit_sum(number):
    return sum(int(digit) for digit in str(abs(number)))


def main():
    number = int(input())
    print(digit_sum(number))


if __name__ == "__main__":
    main()
