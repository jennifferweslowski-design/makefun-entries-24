"""A toddler closes the bedtime deal in a single line."""

import os

LINE = (
    "One more story, pinky promise, and I sleep SO fast you'll think "
    "bedtime was MY idea. Deal, Mama?"
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(LINE)
    else:
        print(LINE)


if __name__ == "__main__":
    main()
