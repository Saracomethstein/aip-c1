def merge_dictionaries(*dictionaries):
    result = {}
    for dictionary in dictionaries:
        result.update(dictionary)
    return result


def main():
    dict_a = {1: 10, 2: 20}
    dict_b = {3: 30, 4: 40}
    dict_c = {5: 50, 6: 60}
    print(merge_dictionaries(dict_a, dict_b, dict_c))


if __name__ == "__main__":
    main()
