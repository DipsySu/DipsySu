"""Trees and flowers on the near bank, with seasonal details."""

from datetime import date
from math import cos, log2, sin, tau
from random import Random

from window import (
    W,
    blend,
    box,
    cross,
    disc,
    dot,
    flush,
    line,
    pick,
    rounded,
)

# First day of the lunar year. Outside this table, ordinary seasonal art remains.
# https://www.chinesealmanac.com/chinese-new-year/
NEW_YEAR = {
    2026: 217,
    2027: 206,
    2028: 126,
    2029: 213,
    2030: 203,
    2031: 123,
    2032: 211,
    2033: 131,
    2034: 219,
    2035: 208,
    2036: 128,
}
FOLIAGE = {
    "spring": ("6e3966", "c95580", "ff8da3", "ffd2bb", "fff3cf"),
    "summer": ("16465a", "167265", "41a36c", "88ce66", "d5ef83"),
    "autumn": ("752d49", "ae4040", "e16b3d", "ffac46", "ffe482"),
    "winter": ("233553", "33527b", "4e83a1", "b5e6ee", "f1ffff"),
}


def season_for(today):
    return ("winter", "spring", "summer", "autumn")[today.month % 12 // 3]


def festival(today):
    if today.month == 12 and 19 <= today.day <= 26:
        return "christmas"
    if today.year in NEW_YEAR:
        month, day = divmod(NEW_YEAR[today.year], 100)
        if -1 <= (today - date(today.year, month, day)).days <= 6:
            return "new-year"
    return ""


def palette(season):
    colors = FOLIAGE[season]
    return pick(
        colors,
        tuple(
            blend(c, "162048", k)
            for c, k in zip(colors, (0.43, 0.43, 0.38, 0.29, 0.12))
        ),
    )


def tree(x, y, height, season, lights=False):
    """A small tree rooted at (x, y)."""
    rng = Random(x)
    ink, shadow, mid, bright, tip = palette(season)
    trunk = pick("663950", "332443")
    top = y - height
    box(x - 1, top + 5, 3, height - 4, trunk)
    box(x - 1, top + 5, 1, height - 5, pick("ac6360", "703c5f"))
    if season == "winter":
        # Three stepped tiers with heavy caps of snow.
        for fraction in (0.85, 0.63, 0.42):
            r = round(height * fraction * 0.41)
            b = top + round(height * fraction)
            t = b - round(height * 0.44)
            for j in range(t, b + 1):
                dx = round((j - t) * r / (b - t))
                if j == b:
                    dx -= 1
                box(x - dx, j, 2 * dx + 1, 1, ink)
                if j < b - 1:
                    box(x - dx, j, dx + 2, 1, shadow)
                    box(x - dx, j, dx // 2 + 1, 1, mid)
                if j < t + (b - t) * 0.57:
                    box(x - dx, j, 2 * dx + 1, 1, bright)
                    box(x - dx, j, dx + 1, 1, tip)
            for dx in range(-r + 2, r - 1, 3):
                dot(x + dx, b - 1, mid)
            if lights:
                for k, dx in enumerate(range(-r + 1, r, 4)):
                    col = ("ff5460", "ffe270", "5bf6f0")[k % 3]
                    box(x + dx, b - 3 + int(2 * cos(dx / r * 2.5)), 2, 2, col)
        if lights:
            cross(x, top - 2, "ffb731", 3)
            cross(x, top - 2, "fff6a3", 1)
        return
    for sign in (-1, 1):
        line(x, y - 4, x + sign * (height // 4), y - height // 2, trunk, 2)
    # Offset the crowns so the two banks are not mirror images.
    r = max(4, round(height * 0.27))
    for dx, dy in [(-r + 2, r), (r - 2, r + 1), (0, 1)]:
        cx, cy = x + dx, top + r + dy + rng.randrange(-1, 2)
        disc(cx, cy, r + 1, r, ink)
        disc(cx, cy - 1, r, r - 1, shadow)
        disc(cx - 1, cy - 3, r - 1, r - 3, mid)
        for j in range(12):
            u, v = rng.randint(-r + 1, r - 1), rng.randint(-r + 1, r - 1)
            if u * u + v * v > r * r:
                continue
            disc(cx + u, cy + v, 2, 1, bright if v < -1 else mid if v < 2 else shadow)
            if v < 0:
                box(cx + u, cy + v - 1, 2, 1, tip)


def lamp(x):
    ink = pick("56364d", "1d1c3c")
    box(x - 1, 112, 3, 19, ink)
    box(x, 113, 1, 17, pick("bb7371", "705879"))
    box(x - 3, 130, 7, 2, ink)
    rounded(x - 4, 107, 9, 10, 2, ink)
    box(x - 2, 109, 5, 6, "fb9961")
    box(x - 1, 109, 3, 5, "fff7b9")
    box(x - 5, 107, 11, 2, ink)
    box(x - 3, 106, 7, 1, ink)
    box(x - 1, 104, 3, 2, ink)
    dot(x, 104, "ffda84")


def flower(x, y, h, color, center="ffec8f"):
    stem, leaf = pick(("1d5353", "6dbd68"), ("124052", "47b88b"))
    box(x, y - h, 1, h, stem)
    for dx, dy in [(-3, 3), (1, 2)]:
        box(x + dx, y - dy, 3, 2, stem)
        box(x + dx, y - dy, 2, 1, leaf)
    disc(x, y - h, 2, 2, pick("893c5e", "2b224a"))
    box(x - 2, y - h - 1, 5, 2, color)
    box(x - 1, y - h - 2, 3, 4, color)
    box(x - 1, y - h - 1, 2, 2, center)


def garden(days, season, holiday):
    rng = Random(196)
    winter = season == "winter"
    ground, base, leaf, tip = pick(
        ("285363", "3a8074", "6cac64", "b4df74"),
        ("142c4c", "1e535e", "338679", "80c990"),
    )
    snow = pick("d8f4f3", "90add6")
    if winter:
        leaf, tip = pick(("529993", "9bd9ce"), ("397489", "83c6cf"))
    elif season == "autumn":
        leaf, tip = pick(("ad804d", "ffd068"), ("ac554d", "ed9858"))
    box(0, 115, W, 33, ground)
    # Low shrubs silhouette the river. Leave a gap in the middle for the ferry.
    for x in range(0, W, 3):
        y = rng.randint(114, 117)
        disc(x, y, 4, 2, ground)
        disc(x, y + 1, 3, 2, base)
        box(x - 1, y - 1, 3, 1, snow if winter else tip)
    # The recent four weeks affect tree size and blossoms, without
    # moving the gardener's watering stops.
    recent = days[-28:]
    extra = min(7, round(log2(1 + sum(d.count for d in recent)) / 1.35))
    for x, h in [
        (22, 28),
        (60, 37),
        (79, 22),
        (93, 30),
        (130, 15),
        (302, 18),
        (322, 29),
        (382, 32),
        (403, 24),
        (425, 36),
    ]:
        tree(x, 127, h + extra, season)
    tree(109, 130, 32 + extra, season, holiday == "christmas")
    # Short rail with gold along its sunlit edge.
    post, trim = pick(("6c465e", "f0ab7e"), ("2b2548", "9a6074"))
    for y in (119, 124):
        box(0, y, W, 3, post)
        box(0, y, W, 1, snow if winter and y == 119 else trim)
    for x in range(6, W, 20):
        box(x, 117, 3, 12, post)
        box(x, 117, 1, 12, trim)
        box(x - 1, 117, 5, 2, post)
        box(x - 1, 116, 5, 1, snow if winter else trim)
    for x in range(0, W, 4):
        r = rng.randint(3, 6)
        y = rng.randint(129, 132)
        disc(x, y, r, r, ground)
        disc(x - 1, y - 1, r - 1, r - 2, base)
        box(x - 2, y - r, 4, 2, leaf)
        box(x - 1, y - r, 2, 1, snow if winter else tip)
        for j in range(4):
            box(
                x + rng.randint(-4, 3),
                y + rng.randint(-2, 2),
                2,
                1,
                rng.choice([ground, leaf, tip]),
            )
    for x in (135, 304):
        lamp(x)
    trail, shade, lit = pick(
        ("dea07c", "b76b63", "ffce90"), ("685475", "423556", "a47083")
    )
    if winter:
        trail, shade, lit = pick(
            ("acc4d3", "778eac", "eff8ec"), ("546c95", "344574", "91a9d0")
        )
    box(0, 134, W, 8, shade)
    box(0, 134, W, 6, trail)
    for x in range(0, W, 4):
        box(x, 134, rng.randint(1, 5), 1, lit)
        box(
            x,
            rng.randint(135, 139),
            rng.randint(1, 3),
            1,
            rng.choice((shade, lit, trail)),
        )
        if x % 12 == 0:
            box(x, 133, 5, 2, ground)
    # Asymmetrical clumps of ground cover, winding around the foreground.
    for x in range(0, W, 3):
        y = rng.randint(141, 144)
        disc(x, y + 1, 4, 3, ground)
        disc(x, y + 1, 3, 2, base)
        box(x - 2, y, 2, 1, leaf)
        line(x, y, x + 1, y - 2, tip)
        if winter:
            box(x, y - 2, 4, 1, snow)
        box(x - 1, y + 3, rng.randint(1, 3), 1, leaf)
    for x in (206, 285):
        disc(x, 138, 5, 1, ground)
        flower(x, 138, 6, "ff6566")
    # Fixed, scattered positions keep the layout stable from day to day.
    colors = ("fff4cd", "ffb741", "ff7d8e", "ff5769")
    patches = [
        89,
        97,
        104,
        114,
        126,
        137,
        149,
        156,
        171,
        179,
        192,
        202,
        215,
        222,
        236,
        242,
        250,
        261,
        275,
        282,
        294,
        300,
        310,
        317,
        327,
        372,
        379,
        391,
    ]
    rng.shuffle(patches)
    for x, day in zip(patches, reversed(recent)):
        if day.level:
            flower(x, 147 if x % 3 else 133, 3 + day.level, colors[day.level - 1])
    streak = 0
    for d in reversed(days):
        if not d.count:
            break
        streak += 1
    for x in [229, 162, 265, 117][: streak // 7]:
        flower(x, 134, 7, "51dbff", "ffffff")
    flush()


def atmosphere(season, holiday):
    rng = Random(6)
    if holiday == "new-year":
        for x, y, r, color in [
            (363, 32, 19, "ffc358"),
            (281, 19, 11, "ff7f98"),
            (211, 12, 9, "7de4fa"),
        ]:
            for j in range(12):
                angle = j * tau / 12
                for a, b in [(0.32, 0.57), (0.76, 0.93)]:
                    line(
                        round(x + a * r * cos(angle)),
                        round(y + a * r * sin(angle)),
                        round(x + b * r * cos(angle)),
                        round(y + b * r * sin(angle)),
                        color,
                    )
                dot(round(x + r * cos(angle)), round(y + r * sin(angle)), "fffbc7")
        flush("gleam")
    if season == "summer":
        for _ in range(18):
            x, y = rng.randint(78, 390), rng.randrange(110, 132)
            dot(x, y, "fff57c")
        flush("glint")
        return
    color = {"winter": "fffdf2", "spring": "ffb5c9", "autumn": "ffab55"}[season]
    for group in ("drift", "drift slow"):
        for _ in range(36 if season == "winter" else 16):
            x, y = rng.randint(20, 428), rng.randint(0, 116)
            if 52 < x < 211 and y < 64:
                continue
            if season == "winter":
                box(x, y, rng.choice([1, 1, 2]), 1, color)
            else:
                box(x, y, 2, 1, color)
                dot(x + 1, y - 1, "ffe7bf")
        flush(group)
