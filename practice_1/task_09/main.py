def main():
    numbers = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89]
    result = [number for number in numbers if number < 5]
    print(result)


if __name__ == "__main__":
    main()
