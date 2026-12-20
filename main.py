"""Draw a wordless snack-heist scene and write it as a PNG.

A proud guard dog boosts a delighted raccoon toward a cookie jar on a
kitchen counter.  Everything is rasterised with the standard library so
the entry runs anywhere Python 3.13 does.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024
PIXELS = bytearray(W * H * 3)


def put(x, y, colour):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PIXELS[i:i + 3] = bytes(colour)


def rect(x0, y0, x1, y1, colour):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, colour)


def ellipse(cx, cy, rx, ry, colour):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(x, y, colour)


def ring(cx, cy, rx, ry, width, colour):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            inner = 1.0 - width / max(rx, ry)
            if inner * inner <= d <= 1.0:
                put(x, y, colour)


def thick_line(x0, y0, x1, y1, width, colour):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = round(x0 + (x1 - x0) * s / steps)
        y = round(y0 + (y1 - y0) * s / steps)
        ellipse(x, y, width, width, colour)


def polygon(points, colour):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        crossings = []
        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                crossings.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        crossings.sort()
        for i in range(0, len(crossings) - 1, 2):
            rect(round(crossings[i]), y, round(crossings[i + 1]) + 1, y + 1, colour)


def star(cx, cy, r, colour):
    points = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        radius = r if i % 2 == 0 else r * 0.45
        points.append((round(cx + radius * math.cos(angle)),
                       round(cy + radius * math.sin(angle))))
    polygon(points, colour)


def cookie(cx, cy, r):
    ellipse(cx, cy, r, r, (196, 132, 62))
    ring(cx, cy, r, r, 5, (150, 94, 40))
    for dx, dy in ((-0.4, -0.3), (0.35, -0.45), (0.05, 0.1),
                   (-0.45, 0.4), (0.5, 0.35)):
        ellipse(cx + round(dx * r), cy + round(dy * r),
                max(4, r // 6), max(4, r // 6), (84, 48, 26))


def scene():
    # Night kitchen wall, window and moon.
    rect(0, 0, W, H, (38, 52, 92))
    rect(0, 760, W, H, (84, 58, 44))
    for x in range(0, W, 128):
        thick_line(x, 760, x - 90, H, 4, (64, 42, 32))
    rect(66, 70, 330, 350, (18, 28, 58))
    rect(66, 70, 330, 92, (122, 84, 52))
    rect(66, 328, 330, 350, (122, 84, 52))
    rect(66, 70, 88, 350, (122, 84, 52))
    rect(308, 70, 330, 350, (122, 84, 52))
    rect(188, 70, 208, 350, (122, 84, 52))
    ellipse(262, 140, 42, 42, (246, 231, 166))
    ellipse(244, 126, 38, 38, (18, 28, 58))
    for sx, sy in ((120, 130), (150, 250), (270, 270), (110, 300)):
        star(sx, sy, 10, (250, 240, 190))

    # Counter on the right with cupboards below.
    rect(560, 470, 1024, 520, (176, 118, 72))
    rect(560, 520, 1024, 790, (104, 72, 54))
    rect(600, 560, 760, 740, (88, 58, 42))
    rect(800, 560, 960, 740, (88, 58, 42))
    ellipse(742, 650, 10, 10, (230, 190, 110))
    ellipse(818, 650, 10, 10, (230, 190, 110))

    # Open cookie jar, lid tipped beside it, snacks spilling out.
    polygon([(760, 300), (930, 300), (905, 475), (785, 475)], (168, 214, 224))
    polygon([(780, 350), (910, 350), (900, 465), (790, 465)], (205, 150, 84))
    rect(748, 278, 942, 308, (120, 178, 196))
    ellipse(972, 452, 52, 20, (120, 178, 196))
    ellipse(972, 440, 16, 14, (90, 140, 160))
    cookie(815, 330, 34)
    cookie(875, 322, 38)
    cookie(700, 462, 30)
    cookie(645, 478, 24)
    cookie(960, 480, 26)
    # Cheese wedge and a sausage string waiting their turn.
    polygon([(600, 470), (690, 470), (690, 415)], (248, 196, 64))
    for hx, hy, hr in ((655, 452, 11), (675, 435, 8), (632, 462, 7)):
        ellipse(hx, hy, hr, hr, (226, 164, 44))
    for i in range(4):
        ellipse(590 + i * 34, 408 + (i % 2) * 16, 20, 15, (168, 74, 62))

    # The guard dog: big, golden, standing tall to give a boost.
    fur = (222, 164, 92)
    dark = (176, 120, 58)
    cream = (250, 226, 182)
    thick_line(300, 700, 190, 610, 34, dark)          # wagging tail
    ellipse(190, 600, 40, 34, fur)
    ellipse(360, 640, 150, 190, fur)                  # body
    ellipse(392, 680, 96, 140, cream)                 # belly
    thick_line(320, 800, 300, 930, 42, fur)           # legs
    thick_line(440, 800, 470, 930, 42, fur)
    ellipse(292, 942, 58, 24, dark)                   # feet
    ellipse(486, 942, 58, 24, dark)
    thick_line(470, 560, 640, 430, 40, fur)           # boosting foreleg
    thick_line(430, 610, 610, 500, 36, fur)           # second foreleg
    ellipse(652, 424, 44, 30, cream)                  # paws under raccoon
    ellipse(622, 502, 42, 28, cream)
    ellipse(350, 360, 132, 118, fur)                  # head
    ellipse(238, 380, 48, 104, dark)                  # floppy ears
    ellipse(462, 380, 48, 104, dark)
    ellipse(350, 430, 84, 58, cream)                  # muzzle
    ellipse(350, 402, 30, 20, (52, 36, 34))           # nose
    for step in range(25):                            # huge open grin
        angle = math.pi * step / 24
        gx = round(350 + 56 * math.cos(angle))
        gy = round(440 + 34 * math.sin(angle))
        ellipse(gx, gy, 6, 6, (90, 52, 36))
    polygon([(322, 452), (378, 452), (368, 524), (334, 524)], (238, 110, 128))
    thick_line(350, 462, 350, 514, 4, (196, 76, 98))  # tongue line
    ellipse(292, 338, 17, 22, (40, 30, 28))           # proud eyes, glancing up
    ellipse(408, 338, 17, 22, (40, 30, 28))
    ellipse(298, 330, 6, 7, (255, 255, 255))
    ellipse(414, 330, 6, 7, (255, 255, 255))
    thick_line(262, 300, 316, 286, 9, dark)           # raised brows
    thick_line(386, 286, 440, 300, 9, dark)
    ellipse(262, 408, 26, 16, (244, 156, 140))        # blush
    ellipse(438, 408, 26, 16, (244, 156, 140))
    # Guard cap, badge and collar: official, and utterly unhelpful.
    polygon([(244, 272), (456, 272), (424, 196), (276, 196)], (44, 74, 140))
    rect(230, 262, 470, 290, (32, 54, 106))
    star(350, 234, 24, (250, 204, 72))
    polygon([(282, 492), (430, 492), (446, 536), (268, 536)], (196, 62, 62))
    star(356, 552, 24, (250, 204, 72))

    # The raccoon, balanced on the paws, hugging its loot.
    grey = (128, 132, 142)
    pale = (226, 228, 232)
    thick_line(612, 420, 522, 352, 26, grey)          # striped tail, curled up
    for tx, ty in ((572, 388), (542, 366)):
        ellipse(tx, ty, 17, 17, (70, 72, 84))
    ellipse(514, 348, 24, 22, pale)
    ellipse(668, 380, 82, 76, grey)                   # body
    ellipse(668, 402, 52, 50, pale)
    thick_line(626, 440, 640, 500, 22, grey)          # dangling feet
    thick_line(706, 440, 724, 498, 22, grey)
    ellipse(642, 508, 26, 14, (70, 72, 84))
    ellipse(730, 506, 26, 14, (70, 72, 84))
    polygon([(606, 268), (632, 196), (664, 258)], grey)   # ears
    polygon([(700, 256), (738, 196), (756, 272)], grey)
    polygon([(618, 254), (634, 218), (650, 252)], pale)
    polygon([(712, 250), (734, 218), (744, 258)], pale)
    ellipse(680, 300, 76, 66, grey)                   # head
    ellipse(680, 322, 54, 40, pale)
    ellipse(642, 292, 30, 20, (52, 54, 66))           # mask
    ellipse(718, 292, 30, 20, (52, 54, 66))
    ellipse(646, 290, 10, 12, (20, 20, 26))
    ellipse(714, 290, 10, 12, (20, 20, 26))
    ellipse(650, 285, 4, 4, (255, 255, 255))
    ellipse(718, 285, 4, 4, (255, 255, 255))
    ellipse(680, 318, 13, 9, (40, 34, 36))
    ring(680, 330, 26, 16, 5, (70, 50, 44))           # smug grin
    rect(650, 326, 710, 340, pale)
    cookie(668, 392, 44)                              # the prize, hugged tight
    thick_line(612, 360, 648, 398, 20, grey)          # arms around it
    thick_line(736, 356, 696, 398, 20, grey)
    cookie(760, 350, 26)                              # one more for the road
    thick_line(724, 330, 756, 348, 16, grey)

    # Crumbs and motion stars sell the caper.
    for cx, cy in ((560, 540), (600, 580), (520, 620), (880, 540), (930, 580)):
        ellipse(cx, cy, 7, 7, (214, 164, 96))
    for sx, sy, sr in ((150, 520, 16), (540, 240, 18), (960, 200, 15)):
        star(sx, sy, sr, (250, 222, 120))


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(PIXELS[y * W * 3:(y + 1) * W * 3])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    scene()
    data = png_bytes()
    if os.path.isdir("/output"):
        target = "/output/entry.png"
    else:
        target = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "entry.png")
    with open(target, "wb") as handle:
        handle.write(data)
    print(target, len(data))


if __name__ == "__main__":
    main()
