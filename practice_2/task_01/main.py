def neighbor_sums(matrix):
    if not matrix:
        return []

    row_count = len(matrix)
    column_count = len(matrix[0])
    if column_count == 0 or any(len(row) != column_count for row in matrix):
        raise ValueError("Матрица должна быть прямоугольной")

    result = []
    for row in range(row_count):
        result_row = []
        for column in range(column_count):
            total = (
                matrix[(row - 1) % row_count][column]
                + matrix[(row + 1) % row_count][column]
                + matrix[row][(column - 1) % column_count]
                + matrix[row][(column + 1) % column_count]
            )
            result_row.append(total)
        result.append(result_row)
    return result


def main():
    matrix = []
    while True:
        line = input().strip()
        if line == "end":
            break
        matrix.append([int(value) for value in line.split()])

    for row in neighbor_sums(matrix):
        print(*row)


if __name__ == "__main__":
    main()
