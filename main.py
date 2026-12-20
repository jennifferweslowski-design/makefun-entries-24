"""An urgent dispatch from the dog, typed with one paw."""

import os

MESSAGE = (
    "urgent: the mailman survived again, I hid one shoe as evidence, "
    "and I sat on the cat. he knows what he did. also dinner?"
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(MESSAGE)
    else:
        print(MESSAGE)


if __name__ == "__main__":
    main()
