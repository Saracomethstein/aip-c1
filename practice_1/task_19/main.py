def pascal_triangle(row_count):
    triangle = []
    row = [1]
    for _ in range(row_count):
        triangle.append(row)
        middle = [row[index] + row[index + 1] for index in range(len(row) - 1)]
        row = [1] + middle + [1]
    return triangle


def main():
    row_count = int(input())
    for row in pascal_triangle(row_count):
        print(*row)


if __name__ == "__main__":
    main()
