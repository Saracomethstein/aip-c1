def convert(seconds):
    if seconds < 0:
        return "Количество секунд не может быть отрицательным"
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def main():
    seconds = int(input())
    print(convert(seconds))


if __name__ == "__main__":
    main()
