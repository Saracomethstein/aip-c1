def common_elements(first, second):
    return [element for element in first if element in second]


def main():
    first = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89]
    second = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    print(common_elements(first, second))


if __name__ == "__main__":
    main()
