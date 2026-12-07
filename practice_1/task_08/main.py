def cipher(text, key):
    return "".join(chr(ord(character) ^ key) for character in text)


def uncipher(text, key):
    return cipher(text, key)


def main():
    text = input()
    key = int(input())
    encrypted = cipher(text, key)
    print(repr(encrypted))
    print(uncipher(encrypted, key))


if __name__ == "__main__":
    main()
