"""A birthday excuse with the confidence of a man holding cake."""

import os

EXCUSE = (
    "I didn't forget your birthday; I remembered it so hard last "
    "Tuesday that I celebrated early, alone, with a whole cake, and "
    "honestly assumed the cake would tell you."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(EXCUSE)
    else:
        print(EXCUSE)


if __name__ == "__main__":
    main()
