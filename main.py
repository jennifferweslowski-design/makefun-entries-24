"""One sentence, one upgrade, one very good bowl of noodles."""

import os

SENTENCE = (
    "Whisk an egg yolk with the seasoning and a splash of steaming "
    "noodle water into a glossy sauce, then toss until every strand "
    "turns silky, rich and clingy like carbonara."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(SENTENCE)
    else:
        print(SENTENCE)


if __name__ == "__main__":
    main()
