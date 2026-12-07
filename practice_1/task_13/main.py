def main():
    elements = input().split()
    if not elements:
        print("Список пуст")
        return
    print(elements[0], elements[-1])


if __name__ == "__main__":
    main()
