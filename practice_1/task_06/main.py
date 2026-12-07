from math import isqrt


def is_prime(number):
    if number < 2:
        return False
    for divisor in range(2, isqrt(number) + 1):
        if number % divisor == 0:
            return False
    return True


def main():
    number = int(input())
    print(is_prime(number))


if __name__ == "__main__":
    main()
