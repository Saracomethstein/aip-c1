def main():
    numbers = [int(value.strip()) for value in input().split(",")]
    print(numbers)
    print(tuple(numbers))


if __name__ == "__main__":
    main()
