"""Pixel art for the sky, riverfront and desk, painted back to front."""

import itertools
import math
import random

W, H = 448, 182


def reset(dark):
    global parts, pixels, night
    parts = []
    pixels = {}
    night = dark
    palette()


def pick(a, b):
    return b if night else a


def dot(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        pixels[(x, y)] = c


def box(x, y, w, h, c):
    for a in range(x, x + w):
        for b in range(y, y + h):
            dot(a, b, c)


def rounded(x, y, w, h, r, c):
    for i in range(h):
        d = max(0, r - min(i, h - 1 - i))
        if d > 2:
            d -= 1
        box(x + d, y + i, w - 2 * d, 1, c)


def line(x, y, X, Y, c, t=1):
    length = max(1, abs(X - x), abs(Y - y))
    for i in range(length + 1):
        box(round(x + (X - x) * i / length), round(y + (Y - y) * i / length), t, t, c)


def path(p, c, t=1):
    for (x, y), (a, b) in itertools.pairwise(p):
        line(x, y, a, b, c, t)


def poly(p, c):
    for y in range(min(b for a, b in p), max(b for a, b in p) + 1):
        xx = []
        for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]):
            if min(y1, y2) <= y < max(y1, y2):
                xx.append(round(x1 + (x2 - x1) * (y - y1) / (y2 - y1)))
        xx.sort()
        for left, right in zip(xx[::2], xx[1::2]):
            box(left, y, right - left + 1, 1, c)
    path(p + [p[0]], c)


def disc(x, y, rx, ry, c):
    for j in range(-ry, ry + 1):
        span = round(rx * math.sqrt(max(0, 1 - (j / (ry + 0.25)) ** 2)))
        box(x - span, y + j, span * 2 + 1, 1, c)


def flush(cls=""):
    """Merge horizontal pixel runs into paths, joining matching rows vertically."""
    global pixels
    items = {}
    for (x, y), c in pixels.items():
        items.setdefault(c, {}).setdefault(y, []).append(x)
    if cls:
        parts.append('<g class="' + cls + '">')
    for c, rows in items.items():
        runs = {}
        for y, xs in sorted(rows.items()):
            for n, seq in itertools.groupby(
                enumerate(sorted(xs)), lambda it: it[1] - it[0]
            ):
                a = [j for i, j in seq]
                runs.setdefault((a[0], len(a)), []).append(y)
        d = []
        for (x, w), ys in runs.items():
            for n, seq in itertools.groupby(enumerate(ys), lambda it: it[1] - it[0]):
                a = [j for i, j in seq]
                d.append(f"M{x} {a[0]}h{w}v{len(a)}h-{w}Z")
        parts.append('<path fill="#' + c + '" d="' + "".join(d) + '"/>')
    if cls:
        parts.append("</g>")
    pixels = {}


def sprite(x, y, rows, colors, flip=False, scale=1):
    for j, row in enumerate(rows.strip("\n").splitlines()):
        for i, ch in enumerate(row[::-1] if flip else row):
            if ch in colors:
                box(x + i * scale, y + j * scale, scale, scale, colors[ch])


def cross(x, y, c, s=2):
    line(x - s, y, x + s, y, c)
    line(x, y - s - 1, x, y + s + 1, c)
    if s >= 3:
        box(x - 1, y - 1, 3, 3, c)


def blend(a, b, p):
    return "".join(
        f"{round((1 - p) * int(a[i : i + 2], 16) + p * int(b[i : i + 2], 16)):02x}"
        for i in (0, 2, 4)
    )


def ramp(steps, band=2):
    for (y, c), (Y, C) in itertools.pairwise(steps):
        for j in range(y, Y, band):
            box(0, j, W, min(Y - j, band), blend(c, C, (j - y) / (Y - y)))


def cloud(x, y, s, seed):
    # Sunlit scalloped edges, with cooler secondary masses
    rng = random.Random(seed)
    shade, mid, lit = pick(
        ("eea9aa", "ffcca8", "fff0c7"), ("5c5494", "915fa5", "ed92af")
    )
    for n, (cx, r) in enumerate(
        [(-36, 4), (-26, 8), (-15, 10), (-4, 16), (8, 10), (18, 7), (25, 5), (36, 3)]
    ):
        r = round(s * r * rng.uniform(0.8, 1.3))
        cx = x + round(cx * s)
        for yy in range(r + 1):
            k = round((r + 1) * 1.18 * math.sqrt(1 - (yy / (r + 0.2)) ** 2))
            box(cx - k, y - yy, 2 * k + 1, 1, lit if yy > r * 0.72 else mid)
    for j in range(round(9 * s)):
        px = x + rng.randint(-int(s * 40), int(s * 32))
        box(px, y + rng.randint(-2, 2), rng.randint(4, 20), 1, mid if j % 2 else shade)
    for j in range(4):
        box(
            x + rng.randint(-36, 25), y + rng.randint(-4, 0), rng.randint(5, 14), 1, lit
        )


def sky():
    ramp(
        pick(
            [
                (0, "579ad9"),
                (18, "87b4e6"),
                (36, "cbbce2"),
                (56, "ffb89f"),
                (74, "ffcd91"),
                (96, "ffe7aa"),
            ],
            [
                (0, "131945"),
                (20, "263574"),
                (42, "4a52a3"),
                (64, "895cb0"),
                (78, "d679a1"),
                (96, "ffa495"),
            ],
        ),
        3,
    )
    rng = random.Random(6)
    if night:
        for _ in range(115):
            x, y = rng.randint(0, W - 1), rng.randrange(58)
            dot(x, y, rng.choice(["7595db", "f4faff", "b3dcff", "8b7acb"]))
        for r, c in [(19, "4b579e"), (15, "5866b3"), (12, "788aca"), (10, "fff2c9")]:
            disc(230, 33, r, r, c)
        disc(234, 30, 8, 8, "5561ab")
        for q in [(229, 27), (231, 25), (235, 25), (236, 31)]:
            dot(*q, "899dee")
    else:
        for r, c in [(28, "ffbd9d"), (23, "ffcd9d"), (19, "ffdda0"), (15, "fff6c7")]:
            disc(227, 66, r, r, c)
    for x, y, s, seed in [
        (47, 17, 1.15, 4),
        (10, 37, 1.3, 5),
        (127, 8, 0.55, 12),
        (356, 40, 1, 18),
        (427, 26, 1.5, 20),
        (422, 61, 1.8, 33),
        (64, 72, 1.6, 12),
        (174, 74, 0.67, 7),
        (295, 68, 0.83, 22),
    ]:
        cloud(x, y, s, seed)
    for x, y, w in [
        (83, 17, 17),
        (96, 15, 11),
        (164, 20, 22),
        (177, 18, 5),
        (207, 49, 17),
        (215, 51, 7),
        (238, 51, 19),
        (192, 61, 24),
        (217, 74, 32),
        (191, 76, 23),
        (255, 14, 8),
        (278, 9, 14),
        (366, 23, 12),
        (394, 43, 24),
        (116, 56, 16),
    ]:
        box(
            x, y, w, 1, pick("ffe3bb", "c889b1") if y > 40 else pick("f5dcda", "6c6db7")
        )
    if not night:
        for x, y in [(200, 26), (210, 21), (205, 18), (326, 43), (333, 41)]:
            path([(x - 2, y - 1), (x, y), (x + 2, y - 1)], "685c89")
    flush()
    for pos, cl in [
        ([(47, 24), (182, 11), (220, 40), (287, 27), (371, 14), (119, 60)], "glint"),
        ([(101, 10), (161, 64), (245, 20), (277, 46), (339, 26), (401, 51)], "gleam"),
    ]:
        for x, y in pos:
            cross(x, y, pick("fff8d7", "fff4d4"), 1)
        flush(cl)


def waterfront(x, width, count, index, front, shadow, lit, glow, cyan):
    rng = random.Random(733 + index)
    activity = min(math.log2(1 + count) / 8, 1)
    top = 90 - rng.randint(0, 4) - round(15 * activity)
    if 179 < x < 244:
        top += 2
    box(x, top, width, 95 - top, front)
    box(x + width - 1, top, 1, 95 - top, shadow)
    if rng.random() < 0.38:
        box(x + 1, top - 2, width - 2, 2, front)
    if rng.random() < 0.22:
        box(x + 1, top - 4, 1, 4, shadow)
        dot(x + 1, top - 4, lit)
    for y in range(91, top, -3):
        for col in range(x + 1, x + width - 1, 2):
            color = rng.choice([glow, lit, cyan])
            dot(col, y, color if rng.random() < activity * 0.91 else shadow)


def city(weekly):
    rng = random.Random(387)
    back, mid, front, shadow, lit, glow, pink, cyan = pick(
        (
            "df92a0",
            "ab79a0",
            "685880",
            "4e4672",
            "ffc69b",
            "ffe2ac",
            "e67386",
            "a9d9da",
        ),
        (
            "855288",
            "52477c",
            "232c62",
            "1c1f46",
            "ed97a1",
            "ffdb8e",
            "fc6096",
            "55d8ee",
        ),
    )
    for z, (lo, hi, col) in enumerate([(64, 83, back), (73, 87, mid)]):
        x = 0
        while x < W:
            w = rng.randint(4, 13)
            y = rng.randint(lo, hi)
            if x > 168 and x < 245:
                y += 6
            if rng.random() < 0.43:
                box(x + 1, y - 2, w - 2, 2, col)
                if rng.random() < 0.5:
                    box(x + w // 2, y - 6, 1, 5, col)
            box(x, y, w, 96 - y, col)
            box(x, y, 1, 95 - y, blend(col, lit, 0.55 if z != 0 else 0.38))
            if z > 0:
                for yy in range(y + 2, 94, 3):
                    for xx in range(x + 2, x + w - 1, 3):
                        if rng.random() < 0.56:
                            box(
                                xx,
                                yy,
                                rng.choice([1, 2]),
                                1,
                                rng.choice([glow, lit, cyan])
                                if night or rng.random() < 0.4
                                else "d59499",
                            )
            x += w + rng.randrange(0, 3)
    # Shanghai World Financial Center, with its open trapezoid at the crown
    for y in range(34, 92):
        w = 5 + (y - 34) // 20
        for x in range(294 - w, 295 + w):
            if 36 <= y <= 42 and abs(x - 294) <= 3 - (y - 36) // 3:
                continue
            dot(
                x,
                y,
                cyan
                if x == 294 - w or y == 34
                else front
                if x <= 294 + (y - 43) // 9
                else shadow,
            )
        if y >= 43 and y % 4 == 0:
            box(295 - w, y, 2 * w - 2, 1, mid)
    # Curving facade of Shanghai Tower
    for y in range(19, 93):
        o = (y - 19) / 74
        a = round(311 + 2 * math.sin(o * 5) - o * 3)
        b = round(318 + 5 * math.sin(o * 2.6) + 5 * o)
        if y < 22:
            a += 22 - y
        split = a + round((b - a) * (0.32 + 0.27 * math.sin(o * 6 + 0.5)))
        box(a, y, b - a, 1, front)
        box(split, y, b - split + 1, 1, shadow)
        dot(a, y, cyan)
        dot(split, y, mid)
        dot(b, y, pink)
        if y % 6 == 0:
            box(a + 1, y, b - a - 1, 1, mid)
        if y % 3 == 2:
            for xx in range(a + 2, b, 3):
                if rng.random() > 0.36:
                    dot(xx, y, rng.choice([cyan, lit, mid]))
    box(313, 18, 5, 1, lit)
    # Jin Mao and shorter clustered towers
    for x, y, w in [(284, 44, 5), (334, 49, 6), (139, 78, 5), (362, 62, 5)]:
        box(x, y - 6, 1, 8, shadow)
        dot(x, y - 6, pink)
        for j in range(y, 94):
            ww = min(w, (j - y) // 4 + 1)
            box(x - ww, j, ww * 2 + 1, 1, shadow)
            if j % 4 == 0:
                box(x - ww, j, ww + 1, 1, glow)
            else:
                dot(x - ww, j, lit)
                dot(x + ww, j, mid)
    # Oriental Pearl
    x = 261
    box(x, 11, 1, 81, shadow)
    box(x - 1, 22, 3, 16, shadow)
    box(x, 16, 1, 9, lit)
    box(x - 1, 23, 3, 2, pink)
    for a in [-1, 0, 1]:
        line(x + 2 * a, 66, x + 10 * a, 93, shadow, 2)
        line(x + 2 * a, 65, x + 10 * a, 93, lit)
        box(x + 2 * a - 1, 40, 2, 36, shadow)
        box(x + 2 * a - 1, 45, 1, 20, lit if a < 1 else mid)
    for y, r in [(30, 2), (44, 6), (69, 9)]:
        disc(x, y, r, r, shadow)
        disc(x, y - 1, r - 1, r - 1, pink)
        disc(x - 1, y - 2, max(1, r - 3), max(1, r - 3), pick("fc9391", "ff88a7"))
        if r > 2:
            box(x - r - 1, y, 2 * r + 3, 2, shadow)
            box(x - r, y, 2 * r, 1, cyan)
            box(x - r + 2, y - 3, 3, 1, glow)
            for j in range(-r + 3, r - 2, 3):
                dot(x + j, y + 2, glow)
    for y in (53, 56, 59):
        box(x - 3, y, 7, 1, front)

    # The nearer buildings sit between the towers and the window uprights.
    # Allocate whole lots so even the partial current week is visible.
    cut = round(len(weekly) * 0.77)
    for start, stop, indices in [
        (51, 249, range(cut)),
        (342, 399, range(cut, len(weekly))),
    ]:
        for j, i in enumerate(indices):
            x = start + j * (stop - start) // len(indices)
            right = start + (j + 1) * (stop - start) // len(indices)
            waterfront(x, right - x, weekly[i], i, front, shadow, lit, glow, cyan)
    box(0, 94, W, 3, shadow)
    for x in range(0, W, 2):
        disc(x, rng.randint(92, 94), rng.randint(1, 4), rng.randint(1, 3), shadow)
        if x % 6 == 0:
            box(x, 94, 2, 1, lit)
        if x % 14 == 0:
            box(x, 93, 1, 1, glow)
    box(0, 96, W, 1, lit)
    ramp(
        pick(
            [(97, "af859f"), (103, "d498a7"), (115, "6d78a2")],
            [(97, "282e68"), (104, "454285"), (115, "252553")],
        ),
        2,
    )
    for i in range(260):
        x = rng.randint(0, W)
        y = rng.randint(97, 114)
        box(x, y, rng.randint(2, 15), 1, rng.choice([front, mid, back, mid]))
    for x, c in [
        (34, cyan),
        (148, lit),
        (261, pink),
        (283, glow),
        (310, cyan),
        (326, lit),
        (89, glow),
        (358, cyan),
        (195, lit),
    ]:
        for n in range(10):
            box(x + rng.randint(-5, 2), rng.randint(97, 114), rng.randint(1, 6), 1, c)
    for j in range(22):
        x = 228 + rng.randint(-14, 12)
        y = rng.randint(97, 114)
        box(
            x - 4,
            y,
            rng.randint(3, 14),
            1,
            rng.choice([lit, glow, pick("fff1bd", "f99db3")]),
        )
    flush()
    for x, y in [(261, 10), (316, 18), (284, 38), (335, 43)]:
        box(x - 1, y, 2, 1, pink)
    flush("glint")
    for x, y in [
        (122, 104),
        (188, 109),
        (220, 103),
        (227, 111),
        (247, 102),
        (275, 107),
        (314, 99),
        (342, 110),
    ]:
        box(x, y, 4, 1, glow)
    flush("gleam")
    # Tiny river ferry
    x, y = 166, 102
    poly([(x, y), (x + 31, y), (x + 28, y + 3), (x + 3, y + 3)], shadow)
    box(x + 4, y - 3, 21, 3, "fff0bf")
    box(x + 8, y - 5, 11, 2, lit)
    box(x + 10, y - 7, 3, 2, pink)
    for a in range(x + 5, x + 24, 3):
        box(a, y - 2, 2, 1, front)
    box(x + 1, y, 28, 1, pink)
    box(x - 9, y + 3, 13, 1, lit)
    box(x - 14, y + 4, 7, 1, glow)
    flush("boat")


def palette():
    global \
        ink, \
        low, \
        edge, \
        wood, \
        top, \
        gleam, \
        ivory, \
        shade, \
        deep, \
        peach, \
        red, \
        coral, \
        shine, \
        leaf, \
        leaf2, \
        leaf3, \
        leaf4, \
        sea
    ink, low, edge, wood, top, gleam = pick(
        ("332a49", "5e3a59", "99505f", "bd6b65", "eb946f", "ffce91"),
        ("151733", "292346", "513659", "81506c", "b06a7a", "f5a778"),
    )
    ivory, shade, deep, peach, red, coral, shine = pick(
        ("fff3c9", "eeb78e", "aa7276", "ffa666", "c23d53", "fa6252", "fff9da"),
        ("ffe7b8", "da8591", "83587c", "ff975e", "b23d60", "ff6961", "fff1b6"),
    )
    leaf, leaf2, leaf3, leaf4, sea = pick(
        ("204157", "25645d", "4a9c75", "a7d776", "6fd4be"),
        ("14253d", "17465c", "318677", "81ceb2", "54e0da"),
    )


def vine(x, y, h, flip, seed):
    rng = random.Random(seed)
    s = -1 if flip else 1
    p = x
    for j in range(y, h, 4):
        q = p + rng.choice([-2, -1, 0, 0, 1, 2])
        line(p, j, q, j + 4, leaf, 2)
        if (j - y) % 8 == 0:
            s = -s
        if j > h - 5:
            s = 1
        n = rng.randint(4, 7) if j < h - 9 else 3
        a = [
            (q, j),
            (q + s * (n - 1), j),
            (q + s * (n + 1), j + 2),
            (q + s * n, j + n),
            (q + s * 3, j + n - 1),
            (q, j + 3),
        ]
        poly(a, leaf)
        poly(
            [
                (q + s, j + 1),
                (q + s * (n - 1), j + 1),
                (q + s * n, j + 3),
                (q + s * (n - 1), j + n - 1),
                (q + s * 3, j + n - 2),
            ],
            rng.choice([leaf2, leaf3]),
        )
        line(q + s, j + 1, q + s * (n - 2), j + 2, leaf4 if j % 3 else leaf3)
        p = q


def pot(x, y, w):
    # plant rooted above the terracotta rim
    for dx, dy in [
        (-13, -13),
        (9, -19),
        (1, -27),
        (-6, -22),
        (13, -11),
        (-10, -6),
        (5, -9),
    ]:
        a = x + dx
        b = y + dy
        line(x, y, a, b, leaf, 2)
        s = 1 if dx > 0 else -1
        poly(
            [
                (a, b),
                (a + 5 * s, b + 2),
                (a + 5 * s, b + 6),
                (a + 2 * s, b + 9),
                (a - 2 * s, b + 6),
                (a - 2 * s, b + 1),
            ],
            ink,
        )
        poly(
            [
                (a, b + 1),
                (a + 4 * s, b + 3),
                (a + 4 * s, b + 6),
                (a + 2 * s, b + 8),
                (a - s, b + 5),
                (a - s, b + 2),
            ],
            leaf3 if dy < -10 else leaf2,
        )
        line(a, b + 1, a + 2 * s, b + 5, leaf4)
    rounded(x - w // 2 + 1, y, w - 2, 15, 2, ink)
    box(x - w // 2 + 3, y + 4, w - 6, 9, edge)
    box(x - w // 2 + 4, y + 4, w - 10, 9, wood)
    box(x - w // 2 + 4, y + 5, 3, 7, top)
    rounded(x - w // 2, y - 1, w, 6, 1, ink)
    box(x - w // 2 + 1, y, w - 2, 3, wood)
    box(x - w // 2 + 1, y, w - 5, 2, peach)
    box(x - w // 2 + 3, y, w - 9, 1, ivory)


def table():
    box(0, 114, W, 34, ink)
    box(0, 115, W, 2, edge)
    box(0, 115, W, 1, gleam)
    box(0, 118, W, 3, low)
    box(0, 121, W, 22, wood)
    box(0, 121, W, 4, top)
    box(0, 121, W, 1, gleam)
    rng = random.Random(77)
    for j in (125, 132, 140):
        box(0, j, W, 1, edge)
        box(0, j + 1, W, 1, top)
    for i in range(140):
        x = rng.randint(0, W)
        y = rng.randint(123, 141)
        box(x, y, rng.randint(3, 28), 1, rng.choice([top, top, edge, wood]))
    for i in range(20):
        box(
            rng.randrange(155, 265),
            rng.randrange(121, 141),
            rng.randrange(8, 26),
            1,
            gleam if i % 3 else top,
        )
    box(0, 142, W, 1, top)
    box(0, 143, W, 1, ink)
    box(0, 144, W, 4, low)
    for x, w, y in [
        (51, 102, 131),
        (17, 48, 134),
        (102, 26, 134),
        (169, 47, 136),
        (354, 99, 133),
        (408, 75, 137),
        (267, 33, 134),
    ]:
        disc(x, y, w // 2, 3, low)


def monitor():
    # A compact all-in-one, with inset glass, floppy slot and keyboard
    rounded(28, 69, 56, 58, 4, ink)
    rounded(32, 71, 50, 54, 3, deep)
    rounded(28, 69, 49, 58, 4, ink)
    rounded(30, 71, 45, 54, 3, shade)
    box(31, 73, 42, 47, ivory)
    box(32, 71, 39, 2, shine)
    box(74, 74, 1, 46, deep)
    for i in range(5):
        box(78, 79 + i * 3, 4, 1, low)
    rounded(33, 75, 38, 32, 3, deep)
    rounded(34, 76, 36, 30, 3, ink)
    rounded(36, 78, 32, 26, 4, "15354a")
    rounded(37, 79, 30, 23, 3, "245365")
    for j in range(81, 102, 3):
        box(38, j, 28, 1, "25485a")
    box(40, 79, 10, 1, "4b8784")
    box(38, 81, 1, 6, "4b8784")
    box(37, 112, 4, 4, deep)
    box(37, 112, 4, 2, coral)
    box(37, 114, 4, 1, peach)
    box(37, 115, 4, 1, leaf3)
    box(52, 112, 18, 3, shade)
    box(53, 112, 16, 2, ink)
    box(65, 116, 3, 1, deep)
    box(33, 121, 38, 1, deep)
    box(34, 125, 43, 4, ink)
    box(36, 126, 36, 2, deep)
    for x, y, w in [(49, 95, 6), (47, 93, 2), (55, 93, 2)]:
        box(x, y, w, 2, sea)
    box(40, 92, 4, 1, "f38a89")
    box(60, 92, 4, 1, "f38a89")
    # Keyboard
    poly([(34, 126), (80, 126), (86, 134), (86, 137), (30, 137), (30, 134)], ink)
    poly([(35, 127), (79, 127), (84, 134), (32, 134)], ivory)
    box(32, 135, 52, 1, deep)
    for j in range(3):
        for i in range(11):
            x = 36 + i * 4 - (j // 2)
            y = 128 + 2 * j
            box(x, y, 3, 1, deep if not (j == 2 and i in (3, 4, 5, 6)) else shade)
    box(74, 132, 6, 1, coral)
    box(76, 128, 2, 3, leaf3)
    # Old Mac mouse cable
    path([(81, 123), (86, 123), (88, 125), (94, 125), (96, 128)], ink)
    rounded(89, 127, 12, 8, 3, ink)
    rounded(90, 128, 10, 5, 2, shade)
    rounded(91, 128, 8, 4, 2, ivory)
    box(93, 129, 4, 1, deep)
    flush()
    for x in [45, 57]:
        box(x, 86, 3, 5, sea)
        box(x, 86, 2, 1, "c6fff0")
    flush("eyes")


def cartridge(x, y):
    rounded(x, y, 21, 23, 2, ink)
    rounded(x + 1, y + 1, 19, 21, 2, red)
    box(x + 1, y + 2, 17, 18, coral)
    box(x + 3, y + 1, 14, 1, peach)
    for j in range(3):
        box(x + 3, y + 3 + j * 2, 5, 1, red)
    box(x + 11, y + 3, 6, 4, red)
    box(x + 12, y + 4, 4, 2, peach)
    rounded(x + 3, y + 9, 14, 10, 1, ink)
    box(x + 4, y + 10, 12, 8, ivory)
    box(x + 5, y + 16, 10, 2, leaf3)
    disc(x + 12, y + 12, 1, 1, peach)
    poly([(x + 4, y + 16), (x + 8, y + 12), (x + 12, y + 16)], leaf2)
    box(x + 7, y + 13, 3, 1, shine)


def coffee(x, y):
    disc(x + 8, y + 17, 13, 2, edge)
    rounded(x + 11, y + 2, 12, 12, 4, ink)
    rounded(x + 12, y + 3, 10, 10, 3, ivory)
    rounded(x + 13, y + 4, 8, 8, 3, ink)
    rounded(x + 14, y + 5, 6, 6, 2, wood)
    rounded(x - 1, y - 1, 18, 19, 3, ink)
    rounded(x, y, 16, 17, 3, shade)
    rounded(x + 1, y + 1, 13, 14, 2, ivory)
    box(x + 1, y, 14, 2, shine)
    box(x + 2, y + 1, 12, 1, low)
    sprite(
        x + 4,
        y + 6,
        """
.rr.rr.
rrrrrrr
rrrrrrr
.rrrrr.
..rrr..
...r...""",
        {"r": coral},
    )
    flush()
    for x0, y0 in [(x + 4, y - 4), (x + 10, y - 7)]:
        path([(x0, y0), (x0 + 1, y0 - 2), (x0 - 1, y0 - 5), (x0, y0 - 7)], shine)
    flush("steam")


def post(x, y):
    # Red wax seal
    poly([(x + 2, y), (x + 30, y), (x + 28, y + 11), (x, y + 11)], ink)
    poly([(x + 3, y + 1), (x + 29, y + 1), (x + 27, y + 10), (x + 1, y + 10)], shade)
    poly(
        [
            (x + 3, y + 2),
            (x + 14, y + 8),
            (x + 28, y + 2),
            (x + 27, y + 10),
            (x + 1, y + 10),
        ],
        ivory,
    )
    path([(x + 3, y + 1), (x + 14, y + 7), (x + 28, y + 1)], deep)
    path([(x + 2, y + 9), (x + 9, y + 5)], deep)
    line(x + 21, y + 5, x + 26, y + 9, deep)
    disc(x + 14, y + 7, 2, 2, red)
    box(x + 13, y + 5, 3, 2, coral)


def stack():
    for x, y, w, c in [
        (389, 126, 49, coral),
        (393, 117, 48, sea),
        (390, 109, 45, peach),
    ]:
        rounded(x, y, w, 10, 2, ink)
        rounded(x + 1, y + 1, w - 2, 8, 2, c)
        box(x + 7, y + 2, w - 9, 6, ivory)
        box(x + 7, y + 6, w - 9, 2, shade)
        box(x + 3, y + 2, 1, 5, shine)
        box(x + 12, y + 4, w - 19, 1, shade)
        if y == 117:
            box(x + 34, y + 3, 4, 10, red)
    pot(414, 94, 23)


def cat():
    # The cat looks out, with a white chest, marmalade patches and a ringed tail.
    k = ink
    shadow = pick("b95640", "ad4050")
    orange = pick("f28243", "e96a41")
    gold = pick("ffb74f", "ff9c48")
    light = pick("ffda79", "ffcd65")

    def fur(p, c):
        poly(p, c)

    # outline
    fur(
        [
            (336, 127),
            (339, 121),
            (341, 111),
            (346, 103),
            (346, 98),
            (341, 94),
            (340, 88),
            (341, 82),
            (340, 72),
            (343, 72),
            (351, 78),
            (363, 77),
            (371, 70),
            (373, 70),
            (374, 84),
            (376, 88),
            (376, 94),
            (372, 100),
            (368, 102),
            (377, 111),
            (381, 123),
            (380, 131),
            (376, 134),
            (338, 134),
            (335, 132),
        ],
        k,
    )
    fur(
        [
            (338, 128),
            (341, 122),
            (343, 112),
            (348, 104),
            (347, 98),
            (343, 93),
            (342, 88),
            (343, 83),
            (342, 74),
            (350, 80),
            (363, 79),
            (371, 73),
            (372, 84),
            (374, 88),
            (374, 94),
            (370, 99),
            (365, 102),
            (375, 112),
            (379, 123),
            (378, 130),
            (375, 132),
            (338, 132),
        ],
        orange,
    )
    fur(
        [
            (343, 84),
            (343, 76),
            (350, 81),
            (363, 80),
            (371, 74),
            (371, 83),
            (368, 87),
            (365, 90),
            (350, 91),
            (344, 89),
        ],
        gold,
    )
    fur(
        [
            (342, 87),
            (344, 83),
            (344, 77),
            (349, 81),
            (353, 80),
            (351, 84),
            (347, 85),
            (346, 93),
            (349, 97),
            (347, 98),
            (343, 94),
        ],
        light,
    )
    path([(345, 80), (346, 83), (348, 82)], shadow)
    fur([(353, 80), (356, 80), (355, 86), (354, 87)], shadow)
    fur([(360, 80), (362, 80), (360, 86), (359, 86)], shadow)
    fur([(366, 81), (370, 76), (370, 83), (368, 85)], shadow)
    for j in (0, 5):
        fur([(374, 87 + j), (367, 88 + j), (371, 89 + j), (374, 90 + j)], shadow)
    fur(
        [
            (344, 94),
            (350, 98),
            (359, 100),
            (365, 99),
            (372, 96),
            (365, 102),
            (357, 103),
            (350, 101),
        ],
        shadow,
    )
    # White bib, hind leg, stripes
    fur(
        [
            (345, 96),
            (350, 99),
            (354, 100),
            (355, 103),
            (359, 104),
            (356, 108),
            (352, 110),
            (350, 117),
            (352, 126),
            (349, 131),
            (338, 131),
            (338, 128),
            (342, 123),
            (343, 115),
            (347, 107),
            (349, 101),
        ],
        shade,
    )
    fur(
        [
            (345, 96),
            (348, 99),
            (351, 101),
            (350, 105),
            (354, 106),
            (350, 110),
            (346, 118),
            (345, 126),
            (341, 127),
            (343, 115),
            (348, 104),
            (348, 100),
        ],
        ivory,
    )
    fur(
        [
            (364, 104),
            (367, 103),
            (373, 111),
            (378, 124),
            (377, 130),
            (372, 132),
            (357, 131),
            (357, 127),
            (361, 121),
            (367, 117),
            (371, 116),
        ],
        shadow,
    )
    fur(
        [
            (354, 128),
            (355, 121),
            (359, 117),
            (365, 116),
            (371, 119),
            (373, 127),
            (371, 131),
            (353, 131),
        ],
        gold,
    )
    fur(
        [(361, 130), (363, 124), (367, 121), (371, 122), (374, 126), (374, 131)], orange
    )
    path([(353, 125), (354, 120), (358, 116), (363, 115)], shadow)
    fur([(368, 106), (359, 107), (370, 110)], shadow)
    fur([(372, 111), (362, 112), (374, 115)], shadow)
    rounded(336, 128, 13, 5, 2, k)
    rounded(337, 128, 11, 4, 2, ivory)
    box(340, 130, 1, 2, deep)
    box(343, 130, 1, 2, deep)
    # Tail curled towards the keyboard
    pts = [
        (373, 125),
        (369, 131),
        (361, 134),
        (351, 134),
        (339, 136),
        (327, 136),
        (320, 133),
        (311, 132),
        (303, 135),
        (300, 134),
    ]
    for r, c in [(5, k), (3, orange)]:
        for (a, b), (x, y) in itertools.pairwise(pts):
            for i in range(max(abs(x - a), abs(y - b)) + 1):
                f = i / max(abs(x - a), abs(y - b))
                disc(round(a + (x - a) * f), round(b + (y - b) * f), r, r, c)
    for x, y in [(362, 134), (349, 134), (337, 136), (323, 134), (313, 132)]:
        line(x, y - 3, x - 2, y + 2, shadow, 2)
    path(
        [
            (369, 129),
            (361, 132),
            (350, 132),
            (339, 134),
            (328, 134),
            (319, 131),
            (313, 130),
            (305, 132),
        ],
        gold,
    )
    disc(301, 134, 3, 3, ivory)
    box(302, 132, 4, 4, ivory)
    line(339, 90, 344, 91, ink)
    line(338, 94, 343, 93, ink)
    # collar and golden bell
    path([(347, 100), (354, 103), (361, 103), (367, 101)], red, 2)
    path([(348, 100), (354, 102), (361, 102)], coral)
    disc(349, 105, 2, 2, ink)
    disc(349, 105, 1, 1, light)


def room():
    # Side casements and recessed window channels
    for x, w in [(0, 16), (431, 17), (44, 6), (399, 7)]:
        box(x, 0, w, 149, ink)
        box(x + 1, 0, w - 3, 148, low)
        box(x + w - 2, 0, 1, 148, edge)
        box(x if x < 220 else x + w - 1, 0, 1, 148, top)
    for i, (x, h) in enumerate(
        [
            (2, 61),
            (9, 78),
            (17, 44),
            (22, 51),
            (32, 26),
            (41, 35),
            (53, 15),
            (61, 6),
            (388, 14),
            (400, 37),
            (409, 23),
            (419, 48),
            (432, 39),
            (442, 73),
        ]
    ):
        vine(x, -4, h, i % 2, 200 + i)

    flush()
    parts.append('<g transform="translate(0 34)">')
    table()
    monitor()
    pot(9, 101, 22)
    cartridge(4, 113)
    coffee(111, 117)
    post(163, 125)
    stack()
    cat()
    flush()
    parts.append("</g>")


def logo():
    letters = {
        "D": [
            "1111100",
            "1111110",
            "1100111",
            "1100011",
            "1100011",
            "1100011",
            "1100011",
            "1100111",
            "1111110",
            "1111100",
        ],
        "i": ["11", "11", "00", "11", "11", "11", "11", "11", "11", "11"],
        "p": [
            "000000",
            "000000",
            "000000",
            "111110",
            "111111",
            "110011",
            "110011",
            "110011",
            "111111",
            "111110",
            "110000",
            "110000",
            "110000",
        ],
        "s": [
            "000000",
            "000000",
            "000000",
            "011111",
            "111111",
            "110000",
            "011110",
            "000011",
            "111111",
            "111110",
        ],
        "y": [
            "000000",
            "000000",
            "000000",
            "110011",
            "110011",
            "110011",
            "110011",
            "110011",
            "111111",
            "011111",
            "000011",
            "111111",
            "111110",
        ],
        "S": [
            "0111110",
            "1111111",
            "1100011",
            "1100000",
            "1111100",
            "0011111",
            "0000011",
            "1100011",
            "1111111",
            "0111110",
        ],
        "u": [
            "000000",
            "000000",
            "000000",
            "110011",
            "110011",
            "110011",
            "110011",
            "110011",
            "111111",
            "011111",
        ],
    }
    coords = set()
    x = 60
    y = 21
    s = 3
    for ch in "Dipsy Su":
        if ch == " ":
            x += 6
            continue
        for row, ln in enumerate(letters[ch]):
            for col, bit in enumerate(ln):
                if bit == "1":
                    for i in range(s):
                        for j in range(s):
                            coords.add((x + col * s + i, y + row * s + j))
        x += (len(letters[ch][0]) + 1) * s
    for d, c in [
        (4, "382a53"),
        (3, "382a53"),
        (2, "382a53"),
        (1, "382a53"),
        (0, "382a53"),
    ]:
        for x1, y1 in coords:
            box(x1 - 2 + d // 2, y1 - 2 + d, 5, 5, c)
    for d, c in [(3, "9b4461"), (2, "ed6f65"), (1, "ff9867")]:
        for x1, y1 in coords:
            dot(x1 + d // 2, y1 + d, c)
    for x1, y1 in coords:
        c = "fff9d7" if y1 < y + 18 else "ffe29f"
        if (x1, y1 - 2) not in coords:
            c = "ffffee"
        if (x1, y1 + 2) not in coords:
            c = "ffc471"
        dot(x1, y1, c)
    for x1, y1, sz in [(82, 61, 2), (153, 23, 2), (208, 56, 2), (56, 20, 1)]:
        cross(x1, y1, "fff7b7", sz)
    flush()


CSS = """
  .eyes { animation: blink 5.4s steps(1) infinite; }
  .boat { animation: sail 32s steps(90) infinite alternate; }
  .glint, .gleam { animation: twinkle 4.3s steps(1) infinite; }
  .gleam { animation-delay: -2s; animation-duration: 3.3s; }
  .steam { animation: rise 3.6s steps(6) infinite; }
@keyframes blink { 0%, 95%, 98%, 100% { transform: none; } 96% { transform: translateY(71px) scaleY(.2); } }
@keyframes sail { from {transform: translateX(-19px)} to {transform: translateX(71px)} }
@keyframes twinkle { 0%, 51%, 100% {opacity:1} 32%, 71% {opacity:.45} 43%, 85% {opacity:.72} }
@keyframes rise { 0% { opacity:0; transform:translate(0,2px) } 20% {opacity:.92} 65% {opacity:.7} 100% {opacity:0; transform:translate(2px,-5px)} }
"""
