def spiral_matrix(size):
    matrix = [[0] * size for _ in range(size)]
    top = 0
    bottom = size - 1
    left = 0
    right = size - 1
    number = 1

    while top <= bottom and left <= right:
        for column in range(left, right + 1):
            matrix[top][column] = number
            number += 1
        top += 1

        for row in range(top, bottom + 1):
            matrix[row][right] = number
            number += 1
        right -= 1

        if top <= bottom:
            for column in range(right, left - 1, -1):
                matrix[bottom][column] = number
                number += 1
            bottom -= 1

        if left <= right:
            for row in range(bottom, top - 1, -1):
                matrix[row][left] = number
                number += 1
            left += 1

    return matrix


def main():
    size = int(input())
    for row in spiral_matrix(size):
        print(*row)


if __name__ == "__main__":
    main()
