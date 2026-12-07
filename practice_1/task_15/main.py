def repeated_sum(number):
    digits = str(abs(number))
    result = int(digits) + int(digits * 2) + int(digits * 3)
    return -result if number < 0 else result


def main():
    number = int(input())
    print(repeated_sum(number))


if __name__ == "__main__":
    main()
