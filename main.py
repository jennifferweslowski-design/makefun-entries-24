"""The first text Mom ever sent, preserved exactly as received."""

import os

TEXT = (
    "HI HONEY the phone changed soup to soul so dinner is at six, "
    "bring your soul. Sorry for shouting. Love Mom (this is Mom)"
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(TEXT)
    else:
        print(TEXT)


if __name__ == "__main__":
    main()
