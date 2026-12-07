def list_difference(first, second):
    return [element for element in first if element not in second]


def main():
    first = input().split()
    second = input().split()
    print(list_difference(first, second))


if __name__ == "__main__":
    main()
