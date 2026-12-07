def bank(a, years):
    balance = a
    for _ in range(years):
        balance *= 1.1
    return balance


def main():
    amount = float(input())
    years = int(input())
    print(f"{bank(amount, years):.2f}")


if __name__ == "__main__":
    main()
