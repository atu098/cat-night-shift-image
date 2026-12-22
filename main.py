# Draft notes — composition choices for "Cat on the Night Shift"
# ---------------------------------------------------------------
# One glance must say: tiny employee, whole store, 3 a.m. So the cat
# is oversized and dead centre, standing on a stool behind a counter
# that spans the full width of the frame; everything else is context.
# Left third is a window onto deep-blue night (moon, rooftops, one
# glowing OPEN pill) to sell the hour without any words. Right third
# is stocked shelving — rows of snack boxes and bottles — so the
# shop reads as a convenience store, not a kitchen.
# A wall clock with its hands at three sits above the cat's head as
# the quiet punchline, echoed by half-mast eyelids and a small yawn.
# The comic action is the stretched paw: the cat leans, one paw
# planted on a fish tin over the red scanner glow, the other paw
# still holding its coffee. A tilted cap, an apron and a blank name
# tag make it staff, not a pet that wandered in.
# Palette is flat and warm inside (teal walls, cream counter, orange
# tabby) against cold navy night, with thick navy outlines on every
# major shape so forms stay legible at thumbnail size. The tail
# curls up past the counter edge as a final cat-shaped signature.
# Rendered at 2x with a hand-written rasteriser, box-downsampled,
# PNG encoded by hand. Standard library only, no image assets.

import math
import os
import struct
import zlib

SS = 2                 # supersampling factor
SIZE = 1024            # final image is SIZE x SIZE
W = SIZE * SS          # working buffer edge
buf = bytearray(W * W * 3)

NAVY = (20, 33, 61)
INK = (26, 30, 46)
WALL_TOP = (31, 92, 92)
WALL_BOT = (23, 70, 74)
NIGHT = (11, 30, 58)
MOON = (250, 230, 170)
CREAM = (252, 240, 214)
COUNTER = (240, 226, 196)
COUNTER_FRONT = (214, 84, 72)
TEAL = (38, 140, 140)
CAT = (245, 158, 66)
CAT_DARK = (214, 116, 40)
CAT_CREAM = (255, 236, 205)
PINK = (244, 150, 160)
RED = (214, 64, 64)
GREEN = (120, 220, 150)


def blend(dst, src, a):
    return tuple(int(d + (s - d) * a) for d, s in zip(dst, src))


def put(x, y, color):
    if 0 <= x < W and 0 <= y < W:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    x0, y0, x1, y1 = (int(v * SS) for v in (x0, y0, x1, y1))
    row = bytes(color) * max(0, x1 - x0)
    for y in range(max(0, y0), min(W, y1)):
        i = (y * W + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def rrect(x0, y0, x1, y1, r, color, outline=None, ow=5):
    if outline:
        rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, outline)
    for yy in range(int(y0 * SS), int(y1 * SS)):
        y = yy / SS
        for xx in range(int(x0 * SS), int(x1 * SS)):
            x = xx / SS
            cx = min(max(x, x0 + r), x1 - r)
            cy = min(max(y, y0 + r), y1 - r)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                put(xx, yy, color)


def ellipse(cx, cy, rx, ry, color, outline=None, ow=5, alpha=1.0):
    if outline:
        ellipse(cx, cy, rx + ow, ry + ow, outline)
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        y = (yy / SS - cy) / ry
        if abs(y) > 1:
            continue
        half = rx * math.sqrt(1 - y * y)
        xa, xb = int((cx - half) * SS), int((cx + half) * SS)
        if alpha >= 1.0:
            row = bytes(color) * max(0, xb - xa)
            i = (yy * W + max(0, xa)) * 3
            if 0 <= yy < W:
                buf[i:i + len(row)] = row
        else:
            for xx in range(xa, xb):
                if 0 <= xx < W and 0 <= yy < W:
                    i = (yy * W + xx) * 3
                    old = tuple(buf[i:i + 3])
                    buf[i:i + 3] = bytes(blend(old, color, alpha))


def circle(cx, cy, r, color, outline=None, ow=5, alpha=1.0):
    ellipse(cx, cy, r, r, color, outline, ow, alpha)


def capsule(x1, y1, x2, y2, r, color, outline=None, ow=4):
    if outline:
        capsule(x1, y1, x2, y2, r + ow, outline)
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    for yy in range(int((min(y1, y2) - r) * SS), int((max(y1, y2) + r) * SS) + 1):
        y = yy / SS
        for xx in range(int((min(x1, x2) - r) * SS), int((max(x1, x2) + r) * SS) + 1):
            x = xx / SS
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            px, py = x1 + t * dx, y1 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                put(xx, yy, color)


def poly(points, color, outline=None, ow=5):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) / (y2 - y1) * (x2 - x1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            xa, xb = int(nodes[i] * SS), int(nodes[i + 1] * SS)
            if 0 <= yy < W and xb > xa:
                row = bytes(color) * (xb - xa)
                j = (yy * W + max(0, xa)) * 3
                buf[j:j + len(row)] = row
    if outline:
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            capsule(x1, y1, x2, y2, ow / 2, outline)


def star(cx, cy, r, color):
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
          (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
          (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
          (cx - r * 0.28, cy - r * 0.28)], color)


def wall():
    for y in range(0, 1024, 4):
        t = y / 1024
        rect(0, y, 1024, y + 4, blend(WALL_TOP, WALL_BOT, t))
    rect(0, 0, 1024, 64, (16, 52, 58))                     # ceiling band
    for cx in (210, 512, 814):                             # hanging lamps
        capsule(cx, 64, cx, 104, 4, NAVY)
        poly([(cx - 52, 140), (cx + 52, 140), (cx + 24, 102), (cx - 24, 102)],
             (250, 196, 92), NAVY, 5)
        circle(cx, 146, 15, (255, 240, 190))
        ellipse(cx, 170, 120, 46, (255, 226, 150), alpha=0.13)


def window():
    rrect(44, 150, 338, 520, 18, NIGHT, NAVY, 7)
    circle(262, 228, 40, MOON)                             # moon + bite
    circle(282, 214, 34, NIGHT)
    for sx, sy, sr in ((96, 210, 9), (150, 268, 7), (110, 330, 6),
                       (300, 320, 7), (206, 190, 6), (250, 392, 6)):
        star(sx, sy, sr, (255, 244, 200))
    for bx, bw, bh in ((52, 70, 120), (128, 56, 86), (190, 78, 140), (272, 58, 96)):
        rect(bx, 520 - bh, bx + bw, 520, (18, 38, 72))     # rooftops
        for wy in range(520 - bh + 16, 500, 30):
            for wx in range(bx + 12, bx + bw - 10, 24):
                if (wx * 7 + wy * 3) % 5:
                    rect(wx, wy, wx + 10, wy + 13, (255, 214, 120))
    capsule(191, 150, 191, 520, 5, NAVY)                   # mullions
    capsule(44, 335, 338, 335, 5, NAVY)
    rrect(96, 452, 286, 500, 24, (30, 40, 80), (255, 120, 160), 5)  # OPEN pill
    for i, dx in enumerate((128, 168, 208, 248)):          # neon letter blobs
        circle(dx, 476, 11, (255, 150, 185))
        circle(dx, 476, 5, (255, 220, 235))


def shelves():
    rrect(648, 150, 982, 540, 14, (24, 74, 78), NAVY, 7)
    snack = [(232, 92, 92), (245, 178, 66), (96, 190, 140), (92, 150, 232),
             (196, 120, 220), (240, 220, 110), (120, 210, 220), (240, 140, 180)]
    for row, sy in enumerate((196, 318, 440)):
        rect(664, sy + 74, 966, sy + 86, (150, 104, 66))   # shelf plank
        rect(664, sy + 86, 966, sy + 92, NAVY)
        x = 676
        i = row * 3
        while x < 920:
            c = snack[i % len(snack)]
            if i % 3 == 2:                                 # bottle
                rrect(x + 8, sy + 18, x + 34, sy + 74, 8, c, NAVY, 4)
                rect(x + 15, sy + 4, x + 27, sy + 20, c)
                rect(x + 14, sy - 4, x + 28, sy + 6, RED)
                rect(x + 12, sy + 40, x + 30, sy + 58, CREAM)
            else:                                          # snack box
                rrect(x, sy + 8, x + 44, sy + 74, 5, c, NAVY, 4)
                circle(x + 22, sy + 34, 12, CREAM)
                rect(x + 8, sy + 54, x + 36, sy + 62, CREAM)
            x += 54
            i += 1


def clock():
    circle(492, 196, 58, CREAM, NAVY, 7)
    for k in range(12):
        a = k * math.pi / 6
        r1 = 44 if k % 3 == 0 else 48
        capsule(492 + r1 * math.sin(a), 196 - r1 * math.cos(a),
                492 + 52 * math.sin(a), 196 - 52 * math.cos(a), 3, NAVY)
    capsule(492, 196, 492, 158, 5, NAVY)                   # minute hand up
    capsule(492, 196, 524, 196, 6, RED)                    # hour hand at 3
    circle(492, 196, 7, NAVY)


def cat():
    # tail curling up on the right, behind the counter edge
    pts = [(590, 760), (660, 736), (706, 684), (714, 612), (686, 556)]
    for i in range(len(pts) - 1):
        capsule(*pts[i], *pts[i + 1], 24, CAT, NAVY, 5)
    for tx, ty in ((700, 648), (708, 592)):
        capsule(tx - 20, ty + 8, tx + 18, ty - 10, 9, CAT_DARK)
    circle(686, 556, 24, CAT_CREAM, NAVY, 5)               # cream tail tip
    # body + apron
    ellipse(468, 660, 168, 168, CAT, NAVY, 7)
    poly([(392, 580), (544, 580), (572, 780), (364, 780)], (250, 248, 240), NAVY, 6)
    rect(392, 580, 544, 612, TEAL)                         # apron bib band
    capsule(420, 580, 452, 512, 10, TEAL)                  # straps
    capsule(516, 580, 484, 512, 10, TEAL)
    rrect(500, 636, 556, 672, 6, (255, 220, 120), NAVY, 4)  # name tag
    circle(516, 654, 7, RED)
    rect(530, 648, 548, 655, NAVY)
    rect(530, 658, 544, 664, NAVY)
    # left arm holding coffee, right arm stretched to the scanner
    capsule(352, 640, 282, 716, 34, CAT, NAVY, 5)
    capsule(566, 626, 648, 684, 32, CAT, NAVY, 5)
    for sx, sy in ((330, 668), (606, 652)):
        capsule(sx - 8, sy - 22, sx + 14, sy + 16, 8, CAT_DARK)
    # ears
    poly([(356, 392), (338, 262), (452, 330)], CAT, NAVY, 7)
    poly([(580, 392), (598, 262), (484, 330)], CAT, NAVY, 7)
    poly([(368, 368), (358, 300), (424, 338)], PINK)
    poly([(568, 368), (578, 300), (512, 338)], PINK)
    # head
    ellipse(468, 438, 158, 132, CAT, NAVY, 7)
    ellipse(468, 492, 92, 66, CAT_CREAM)                   # muzzle patch
    for dx in (-52, 0, 52):                                # forehead stripes
        capsule(468 + dx, 322, 468 + dx, 356, 8, CAT_DARK)
    for sx, flip in ((330, 1), (606, -1)):                 # cheek stripes
        capsule(sx, 452, sx + 34 * flip, 462, 7, CAT_DARK)
        capsule(sx, 486, sx + 30 * flip, 490, 7, CAT_DARK)
    # tilted staff cap
    poly([(372, 356), (392, 292), (540, 276), (568, 340)], RED, NAVY, 6)
    capsule(356, 362, 584, 332, 15, (178, 44, 52), NAVY, 5)
    circle(468, 282, 13, CREAM, NAVY, 4)
    # sleepy eyes: heavy lids over dark eyes
    for ex in (408, 528):
        ellipse(ex, 438, 27, 30, (255, 255, 255), NAVY, 5)
        circle(ex, 448, 13, INK)
        circle(ex + 5, 442, 4, (255, 255, 255))
        poly([(ex - 30, 404), (ex + 30, 404), (ex + 28, 434), (ex - 28, 434)], CAT)
        capsule(ex - 28, 434, ex + 28, 434, 5, NAVY)
    ellipse(468, 486, 15, 10, PINK, NAVY, 4)               # nose
    ellipse(468, 524, 17, 21, (120, 52, 60), NAVY, 4)      # yawn
    ellipse(468, 534, 10, 9, PINK)
    for side in (-1, 1):                                   # whiskers
        for dy, tilt in ((-8, -14), (8, 2), (24, 18)):
            capsule(468 + side * 70, 492 + dy, 468 + side * 168, 492 + dy + tilt,
                    3, (255, 250, 238))
    ellipse(356, 492, 26, 15, PINK, alpha=0.55)            # blush
    ellipse(580, 492, 26, 15, PINK, alpha=0.55)


def counter_and_till():
    rect(0, 742, 1024, 1024, COUNTER_FRONT)                # counter front
    for x in range(36, 1024, 92):                          # front stripes
        rect(x, 742, x + 34, 1024, (196, 66, 58))
    circle(512, 888, 74, CREAM, NAVY, 7)                   # paw-print logo
    ellipse(512, 908, 34, 27, COUNTER_FRONT)
    for dx, dy in ((-44, -26), (-16, -42), (16, -42), (44, -26)):
        ellipse(512 + dx, 888 + dy, 13, 17, COUNTER_FRONT)
    rrect(24, 700, 1000, 748, 12, COUNTER, NAVY, 7)        # counter top
    rect(24, 700, 1000, 716, (255, 248, 228))
    # register on the right
    rrect(742, 588, 946, 706, 14, (52, 64, 92), NAVY, 7)
    rrect(766, 496, 922, 596, 12, (52, 64, 92), NAVY, 7)   # screen housing
    rrect(782, 512, 906, 580, 8, (24, 60, 48))
    for i, bw in enumerate((86, 58, 96)):                  # glowing till lines
        rect(796, 526 + i * 18, 796 + bw, 534 + i * 18, GREEN)
    for ky in range(3):                                    # keys
        for kx in range(5):
            rrect(764 + kx * 36, 606 + ky * 30, 792 + kx * 36, 628 + ky * 30,
                  5, CREAM if (kx + ky) % 4 else (250, 196, 92))
    rect(872, 470, 906, 512, (255, 255, 255))              # receipt curl
    poly([(872, 470), (906, 470), (898, 448), (880, 448)], (255, 255, 255), NAVY, 4)
    for i in range(3):
        rect(878, 478 + i * 10, 900, 483 + i * 10, (170, 180, 200))
    # scanner plate with red glow, under the stretched paw
    ellipse(668, 706, 96, 26, (255, 90, 90), alpha=0.35)
    rrect(596, 688, 742, 716, 10, (40, 46, 70), NAVY, 6)
    rect(612, 696, 726, 704, (255, 70, 70))
    # fish tin on the scanner, wider than the paw so the fish shows
    ellipse(668, 688, 66, 20, (190, 205, 220), NAVY, 5)
    rect(602, 688, 734, 704, (120, 170, 220))
    ellipse(668, 688, 54, 13, (220, 235, 248))
    poly([(622, 688), (652, 676), (688, 688), (652, 700)], (70, 120, 190))
    poly([(688, 688), (708, 678), (708, 698)], (70, 120, 190))
    circle(640, 686, 3, NAVY)
    # onigiri, milk bottle and tip jar along the counter
    poly([(120, 700), (162, 632), (204, 700)], (255, 255, 252), NAVY, 6)
    rect(142, 668, 182, 700, (30, 60, 52))
    rrect(228, 628, 268, 702, 10, (240, 248, 255), NAVY, 5)
    rect(240, 606, 256, 632, (240, 248, 255))
    rect(238, 596, 258, 610, RED)
    rect(234, 652, 262, 678, (120, 190, 240))
    poly([(906, 700), (918, 640), (972, 640), (984, 700)], (200, 230, 240), NAVY, 5)
    for cx, cy in ((932, 684), (956, 688), (944, 668)):
        circle(cx, cy, 12, (250, 205, 90), NAVY, 4)
    # coffee cup in the left paw, raised clear of the counter edge
    poly([(238, 644), (248, 716), (300, 716), (310, 644)], (255, 255, 255), NAVY, 6)
    rect(234, 632, 314, 648, RED)
    rect(244, 664, 304, 690, (196, 140, 92))
    capsule(258, 606, 252, 626, 4, (220, 235, 240))        # steam curls
    capsule(288, 606, 294, 626, 4, (220, 235, 240))
    ellipse(274, 700, 27, 24, CAT, NAVY, 5)                # paw gripping the cup
    for dx in (-14, 0, 14):
        capsule(274 + dx, 686, 274 + dx, 700, 3, CAT_DARK)
    # right paw planted on the fish tin
    ellipse(676, 660, 34, 24, CAT, NAVY, 6)
    for dx in (-17, 0, 17):
        capsule(676 + dx, 645, 676 + dx, 660, 3, CAT_DARK)


def downsample():
    out = bytearray(SIZE * SIZE * 3)
    for y in range(SIZE):
        for x in range(SIZE):
            i = (y * SIZE + x) * 3
            for c in range(3):
                total = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * W + x * SS) * 3 + c
                    for dx in range(SS):
                        total += buf[base + dx * 3]
                out[i + c] = total // (SS * SS)
    return bytes(out)


def write_png(path, pixels):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    wall()
    window()
    shelves()
    clock()
    cat()
    counter_and_till()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, downsample())
    print(f"wrote {path}: {SIZE}x{SIZE} PNG, {size} bytes")


if __name__ == "__main__":
    main()
