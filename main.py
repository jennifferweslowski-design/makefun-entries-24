"""The alarm clock finally texts back after the fifth snooze."""

import os

TEXT = (
    "Fifth snooze. I have sent your 9 a.m. meeting a photo of you "
    "drooling into the pillow and said you are 'circling back.'"
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(TEXT)
    else:
        print(TEXT)


if __name__ == "__main__":
    main()
