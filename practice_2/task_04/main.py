def substitute(text, source_alphabet, target_alphabet):
    if len(source_alphabet) != len(target_alphabet):
        raise ValueError("Алфавиты должны быть одинаковой длины")
    if len(set(source_alphabet)) != len(source_alphabet):
        raise ValueError("Символы исходного алфавита должны быть уникальны")
    if len(set(target_alphabet)) != len(target_alphabet):
        raise ValueError("Символы конечного алфавита должны быть уникальны")

    replacements = dict(zip(source_alphabet, target_alphabet))
    return "".join(replacements[character] for character in text)


def main():
    source_alphabet = input()
    target_alphabet = input()
    original = input()
    encrypted = input()
    print(substitute(original, source_alphabet, target_alphabet))
    print(substitute(encrypted, target_alphabet, source_alphabet))


if __name__ == "__main__":
    main()
