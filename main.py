"""One-line review of my alarm clock, written to the entry file."""

import os

REVIEW = (
    "Five stars: 400 mornings, zero sick days, and its snooze button "
    "has seen me at my absolute worst and told no one."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(REVIEW)
    else:
        print(REVIEW)


if __name__ == "__main__":
    main()
