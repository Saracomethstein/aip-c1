import argparse
from pathlib import Path


def file_extension(filename):
    extension = Path(filename).suffix
    if not extension or extension == ".":
        return "Unknown file type"
    return extension[1:]


def main():
    parser = argparse.ArgumentParser(description="Определить расширение файла")
    parser.add_argument("filename", help="Имя файла")
    arguments = parser.parse_args()
    print(file_extension(arguments.filename))


if __name__ == "__main__":
    main()
