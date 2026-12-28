#!/usr/bin/env python3
"""One image: a cat beside a wrecked sofa, swearing it was never there.

Procedural illustration, Python standard library only. Deterministic:
a fixed seed drives every speckle, so repeated runs are byte-identical.
Writes exactly one 1024x1024 PNG to /output/entry.png.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
rng = random.Random(20261228)
px = bytearray(W * H * 3)


def blend(x, y, col, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i + 1], px[i + 2] = col
        else:
            px[i] = int(px[i] * (1 - a) + col[0] * a)
            px[i + 1] = int(px[i + 1] * (1 - a) + col[1] * a)
            px[i + 2] = int(px[i + 2] * (1 - a) + col[2] * a)


def mix(c1, c2, t):
    return tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3))


def shade(col, f):
    return tuple(max(0, min(255, int(c * f))) for c in col)


def rect(x0, y0, x1, y1, col, a=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, col, a)


def vgrad(x0, y0, x1, y1, top, bot):
    span = max(1, y1 - y0)
    for y in range(max(0, y0), min(H, y1)):
        col = mix(top, bot, (y - y0) / span)
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, col)


def ellipse(cx, cy, rx, ry, col, a=1.0, light=None):
    """Filled ellipse; optional radial-ish shading toward upper-left."""
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        if abs(t) >= 1:
            continue
        half = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - half), int(cx + half) + 1):
            c = col
            if light is not None:
                d = math.hypot((x - cx + rx * 0.35) / rx, (y - cy + ry * 0.4) / ry)
                c = mix(light, col, min(1.0, d * 0.85))
            blend(x, y, c, a)


def rrect(x0, y0, x1, y1, r, col, a=1.0, light=None):
    """Rounded rectangle via four corner ellipses plus slabs."""
    rect(x0 + r, y0, x1 - r, y1, col, a)
    rect(x0, y0 + r, x1, y1 - r, col, a)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, col, a)
    if light is not None:  # soft top sheen
        ellipse((x0 + x1) // 2, y0 + (y1 - y0) // 5, (x1 - x0) // 2, (y1 - y0) // 4,
                light, 0.16)


def poly(points, col, a=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                blend(x, y, col, a)


def capsule(x1, y1, x2, y2, r, col, a=1.0):
    """Thick round-capped line segment."""
    xlo, xhi = int(min(x1, x2) - r - 1), int(max(x1, x2) + r + 1)
    ylo, yhi = int(min(y1, y2) - r - 1), int(max(y1, y2) + r + 1)
    dx, dy = x2 - x1, y2 - y1
    ln2 = dx * dx + dy * dy or 1
    for y in range(max(0, ylo), min(H, yhi)):
        for x in range(max(0, xlo), min(W, xhi)):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / ln2))
            if math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)) <= r:
                blend(x, y, col, a)


def curve(points, r, col, a=1.0):
    for i in range(len(points) - 1):
        capsule(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], r, col, a)


def speckle(x0, y0, x1, y1, n, cols, rmax=3, a=0.5):
    for _ in range(n):
        x, y = rng.randint(x0, x1), rng.randint(y0, y1)
        ellipse(x, y, rng.randint(1, rmax), rng.randint(1, rmax), rng.choice(cols), a)


# ---------------------------------------------------------------- palette
WALL_T, WALL_B = (246, 226, 196), (232, 199, 160)
FLOOR_T, FLOOR_B = (176, 124, 82), (138, 90, 56)
TEAL, TEAL_L, TEAL_D = (24, 116, 122), (52, 156, 158), (13, 74, 82)
CREAM = (250, 244, 230)
ORANGE, ORANGE_L, ORANGE_D = (238, 138, 44), (252, 176, 92), (196, 96, 26)
DARK = (52, 36, 28)

# ---------------------------------------------------------------- room
vgrad(0, 0, W, 700, WALL_T, WALL_B)
vgrad(0, 700, W, H, FLOOR_T, FLOOR_B)
rect(0, 688, W, 706, (214, 176, 132))                      # skirting board
for i in range(9):                                          # floor plank seams
    y = 716 + i * 38
    rect(0, y, W, y + 3, shade(FLOOR_B, 0.82), 0.55)
for i in range(14):                                         # plank joints
    x = (i * 173) % W
    rect(x, 706 + (i % 4) * 76, x + 3, 782 + (i % 4) * 76, shade(FLOOR_B, 0.85), 0.4)
speckle(0, 706, W - 1, H - 1, 2600, [shade(FLOOR_T, 1.08), shade(FLOOR_B, 0.9)], 2, 0.35)

# framed picture, top centre-left (abstract hills, no letters)
rrect(96, 64, 372, 268, 10, (110, 72, 44))
rrect(112, 80, 356, 252, 6, (196, 224, 232))
ellipse(292, 128, 34, 34, (250, 206, 96))
poly([(112, 252), (200, 150), (286, 252)], (96, 150, 104))
poly([(210, 252), (300, 168), (356, 252)], (72, 128, 88))

# hanging plant, top-left corner
capsule(52, 0, 52, 92, 4, (120, 84, 52))
poly([(18, 92), (88, 92), (74, 150), (32, 150)], (178, 92, 62))
for ang in range(-70, 80, 18):
    ex = 52 + int(74 * math.sin(math.radians(ang)))
    ey = 96 - int(58 * math.cos(math.radians(ang))) + 30
    curve([(52, 96), ((52 + ex) // 2, ey - 26), (ex, ey + 44)], 7, (62, 138, 80))
    ellipse(ex, ey + 48, 15, 9, (80, 160, 94))

# rug under everything
ellipse(520, 918, 500, 104, (168, 62, 58))
ellipse(520, 918, 452, 88, (188, 82, 70))
ellipse(520, 918, 392, 70, (206, 120, 96))
speckle(90, 850, 950, 990, 2200, [(150, 52, 50), (222, 150, 120)], 2, 0.3)

# ---------------------------------------------------------------- sofa
# shadow, back, arms, base
ellipse(700, 862, 330, 46, (90, 58, 40), 0.45)
rrect(372, 286, 992, 640, 56, TEAL_D)                       # back shell
rrect(392, 306, 668, 560, 44, TEAL, light=TEAL_L)           # left back cushion
rrect(682, 306, 962, 560, 44, TEAL, light=TEAL_L)           # right back cushion
rrect(372, 540, 992, 838, 40, shade(TEAL, 0.9))             # seat base
rrect(884, 452, 1006, 838, 52, shade(TEAL, 0.94), light=TEAL_L)  # right arm
rrect(348, 500, 452, 838, 48, shade(TEAL, 0.96), light=TEAL_L)   # left arm
rrect(452, 584, 700, 740, 36, mix(TEAL, TEAL_L, 0.35), light=TEAL_L)   # left seat
rrect(706, 584, 896, 740, 36, mix(TEAL, TEAL_L, 0.3), light=TEAL_L)    # right seat
for x in (500, 610, 760, 850):                              # tufting buttons
    ellipse(x, 420, 9, 9, TEAL_D)
    ellipse(x - 3, 417, 3, 3, TEAL_L)
speckle(380, 300, 990, 830, 5200, [shade(TEAL, 1.1), shade(TEAL, 0.88)], 2, 0.28)

# cat-shaped dent pressed into the left back cushion
DENT = shade(TEAL, 0.62)
ellipse(548, 452, 86, 92, DENT, 0.85)                       # dented body hollow
ellipse(548, 362, 52, 46, DENT, 0.85)                       # dented head hollow
poly([(508, 336), (518, 292), (542, 328)], DENT)            # ear dents
poly([(556, 328), (580, 292), (590, 336)], DENT)
curve([(624, 520), (676, 540), (668, 470)], 17, DENT, 0.8)  # tail groove
ellipse(548, 452, 86, 92, TEAL_L, 0.10)

# claw gashes tearing the left seat cushion, stuffing bursting out
def gash(x, y, length, ang, width=13):
    ex, ey = x + length * math.cos(ang), y + length * math.sin(ang)
    capsule(x, y, ex, ey, width, (8, 34, 40))               # dark tear
    capsule(x, y - width, ex, ey - width, 5, shade(TEAL_L, 1.12))  # curled lip
    capsule(x, y + width, ex, ey + width, 5, shade(TEAL, 0.7))
    for t in (0.08, 0.34, 0.60, 0.88):                      # stuffing puffs,
        cx = x + (ex - x) * t + rng.randint(-9, 9)           # small enough that
        cy = y + (ey - y) * t + rng.randint(-8, 8)           # the tear shows
        r = rng.randint(13, 22)
        ellipse(int(cx), int(cy) - 4, r, int(r * 0.72), CREAM, light=(255, 255, 252))
        ellipse(int(cx) - r // 3, int(cy) - 4 - r // 3, r // 2, r // 3, (255, 255, 250), 0.8)

for i, (gx, gy) in enumerate([(486, 622), (492, 662), (500, 702)]):
    gash(gx, gy, 178, 0.16 + i * 0.05)
gash(760, 640, 120, 0.22, 10)                               # smaller set, right seat
gash(766, 678, 112, 0.26, 10)
# one huge rip down the left armrest
gash(392, 560, 150, 1.25, 12)

# toppled cushion on the floor, clawed side up, thick side showing
poly([(556, 852), (802, 826), (848, 936), (602, 966)], shade(TEAL, 0.72))
poly([(556, 838), (802, 812), (848, 922), (602, 952)], shade(TEAL, 0.92))
poly([(556, 838), (802, 812), (816, 852), (574, 880)], TEAL_L)
for i in range(3):
    gash(622 + i * 8, 868 + i * 26, 148, 0.10, 9)

# ---------------------------------------------------------------- cat
# sitting foreground-left, giant; body, haunch, tail first
ellipse(238, 934, 196, 40, (90, 58, 40), 0.45)              # ground shadow
curve([(356, 896), (452, 920), (470, 852), (420, 806)], 30, ORANGE)   # tail
curve([(356, 896), (452, 920), (470, 852), (420, 806)], 30, ORANGE_D, 0.0)
for tx, ty in [(448, 896), (466, 856), (438, 820)]:         # tail stripes
    capsule(tx - 16, ty + 12, tx + 16, ty - 12, 9, ORANGE_D, 0.85)
ellipse(238, 742, 168, 196, ORANGE, light=ORANGE_L)         # body
ellipse(238, 792, 104, 138, (252, 214, 168), light=(255, 232, 200))  # belly
for i in range(5):                                          # body stripes
    y = 640 + i * 52
    capsule(96, y, 150, y + 16, 10, ORANGE_D, 0.75)
    capsule(382, y, 328, y + 16, 10, ORANGE_D, 0.75)
ellipse(118, 884, 78, 52, ORANGE, light=ORANGE_L)           # haunches / feet
ellipse(358, 884, 78, 52, ORANGE, light=ORANGE_L)
for fx in (86, 118, 150, 326, 358, 390):                    # toe lines
    capsule(fx, 902, fx, 924, 4, ORANGE_D, 0.8)
# front leg planted neatly, paw together
capsule(196, 760, 196, 896, 34, ORANGE)
ellipse(196, 906, 44, 26, ORANGE_L)
# raised "not me" paw, held up beside the head
capsule(352, 716, 428, 586, 32, ORANGE)
ellipse(436, 566, 46, 52, ORANGE_L)                         # raised paw pad side
ellipse(436, 578, 24, 28, (244, 150, 150))                  # main pad
for dx, dy in [(-30, -34), (-10, -44), (12, -44), (30, -32)]:
    ellipse(436 + dx, 566 + dy, 11, 13, (244, 150, 150))    # toe beans

# head: huge, round, theatrical innocence
poly([(128, 470), (104, 330), (224, 408)], ORANGE)          # ears
poly([(348, 470), (372, 330), (252, 408)], ORANGE)
poly([(140, 442), (126, 364), (200, 412)], (244, 164, 164))
poly([(336, 442), (350, 364), (276, 412)], (244, 164, 164))
ellipse(238, 520, 168, 148, ORANGE, light=ORANGE_L)
ellipse(238, 586, 104, 74, (252, 214, 168), light=(255, 232, 200))  # muzzle
for i, dx in enumerate((-52, 0, 52)):                       # forehead stripes
    capsule(238 + dx, 392, 238 + dx, 440, 9, ORANGE_D, 0.8)
capsule(84, 512, 140, 526, 9, ORANGE_D, 0.7)                # cheek stripes
capsule(392, 512, 336, 526, 9, ORANGE_D, 0.7)
speckle(90, 400, 390, 650, 900, [shade(ORANGE, 1.07), shade(ORANGE, 0.93)], 2, 0.3)

# raised innocent brows: high smooth arcs, lifted clear of the eyes
curve([(124, 464), (146, 444), (168, 438), (190, 444), (212, 462)], 7, ORANGE_D)
curve([(264, 462), (286, 444), (308, 438), (330, 444), (352, 464)], 7, ORANGE_D)
# wide round eyes, pupils rolled up and away from the sofa
for ex in (168, 308):
    ellipse(ex, 522, 44, 50, (255, 255, 252))
    ellipse(ex, 522, 44, 50, DARK, 0.0)
    ellipse(ex - 14, 496, 21, 24, (64, 140, 92))            # iris, up-left
    ellipse(ex - 14, 496, 10, 13, (24, 20, 18))             # pupil
    ellipse(ex - 20, 486, 6, 6, (255, 255, 255))            # glint
    curve([(ex - 44, 510), (ex, 470), (ex + 44, 510)], 7, ORANGE_D)  # upper lid line
# nose and small "o" mouth of pure shock
poly([(222, 572), (254, 572), (238, 592)], (232, 110, 120))
ellipse(238, 622, 15, 19, (120, 52, 48))
ellipse(238, 630, 9, 9, (196, 96, 96))
# whiskers, splayed
for side in (-1, 1):
    for i, dy in enumerate((-16, 2, 20)):
        curve([(238 + side * 56, 588 + dy // 2),
               (238 + side * 150, 578 + dy),
               (238 + side * 228, 566 + dy * 2)], 3, (255, 250, 240), 0.9)

# evidence ON the cat: stuffing stuck to raised paw, head, tail tip
def stuffing(cx, cy, r):
    for _ in range(7):
        ox, oy = rng.randint(-r, r), rng.randint(-r // 2, r // 2)
        rr = rng.randint(r // 2, r)
        ellipse(cx + ox, cy + oy, rr, int(rr * 0.75), CREAM, light=(255, 255, 252))

stuffing(452, 520, 30)                                      # on the raised paw
stuffing(330, 392, 26)                                      # on top of the head
stuffing(424, 800, 24)                                      # on the tail tip
stuffing(150, 700, 20)                                      # on the shoulder

# scattered stuffing clumps + drifting fur everywhere
for cx, cy, r in [(520, 780, 30), (640, 796, 24), (470, 830, 22), (740, 770, 20),
                  (880, 820, 26), (430, 940, 24), (700, 962, 28), (910, 940, 22),
                  (300, 968, 20), (560, 700, 18)]:
    stuffing(cx, cy, r)
for _ in range(42):                                         # fur tufts in the air
    x, y = rng.randint(60, 980), rng.randint(300, 940)
    curve([(x, y), (x + rng.randint(6, 14), y - rng.randint(3, 8)),
           (x + rng.randint(16, 28), y + rng.randint(-2, 4))], 2, ORANGE_L, 0.55)
speckle(380, 560, 990, 760, 900, [ORANGE_L, ORANGE], 2, 0.45)    # fur on the sofa

# soft window light from upper left + vignette
for y in range(H):
    for x in range(W):
        d = math.hypot(x - 120, y - 60) / 1250.0
        f = 1.10 - 0.30 * min(1.0, d)
        i = (y * W + x) * 3
        px[i] = max(0, min(255, int(px[i] * f)))
        px[i + 1] = max(0, min(255, int(px[i + 1] * f)))
        px[i + 2] = max(0, min(255, int(px[i + 2] * f)))

# deterministic fine grain (rich file, illustrated texture). One shared
# luminance offset per pixel keeps the PNG rich yet safely under 1 MiB.
g = random.Random(777)
for i in range(0, W * H * 3, 3):
    if g.random() < 0.25:
        continue
    d = g.randint(-2, 2)
    for k in range(3):
        v = px[i + k] + d
        px[i + k] = 0 if v < 0 else 255 if v > 255 else v


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        size = write_png(out)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
        size = write_png(out)
    print(f"wrote {out} {size} bytes {W}x{H}")


if __name__ == "__main__":
    main()
