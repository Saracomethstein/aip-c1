def main():
    text = input()
    character = input()
    if len(character) != 1:
        print("Нужно ввести ровно один символ")
        return
    print(text.count(character))


if __name__ == "__main__":
    main()
