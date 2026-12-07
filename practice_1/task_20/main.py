def is_palindrome(text):
    normalized = "".join(character for character in text.casefold() if character.isalnum())
    return normalized == normalized[::-1]


def main():
    text = input()
    print(is_palindrome(text))


if __name__ == "__main__":
    main()
