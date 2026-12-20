"""One sentence for the evening the Wi-Fi gives up."""

import os

PLAN = (
    "When the Wi-Fi dies, I light a candle, excavate the junk drawer "
    "like an archaeologist, and finally learn what the houseplant "
    "has been thinking all year."
)


def main():
    if os.path.isdir("/output"):
        with open("/output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(PLAN)
    else:
        print(PLAN)


if __name__ == "__main__":
    main()
