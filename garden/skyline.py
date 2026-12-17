"""Seasonal Shanghai riverfront. Coordinates are doubled when composited."""

from datetime import date
from math import log2
from random import Random

from pixels import Canvas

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


def landmarks(c, dark):
    ink, face, trim = (
        ("16224d", "424d95", "67dbed") if dark else ("503e66", "816598", "ffd79e")
    )
    # Shanghai Tower twists from a narrow, offset crown.
    for y in range(5, 40):
        left = 340 + (1 if 10 < y < 22 else 0) - y // 18
        right = 343 + min(3, y // 6)
        c.box(left, y, right - left + 1, 1, ink)
        c.box(left, y, 1 + y // 12, 1, face)
        if y % 3 == 0:
            c.box(left + 1, y, 2, 1, trim)
    # The opening in the World Financial Center is transparent.
    c.box(327, 11, 7, 1, ink)
    c.box(327, 12, 1, 5, ink)
    c.box(333, 12, 1, 5, ink)
    c.box(327, 16, 7, 23, ink)
    c.box(328, 17, 1, 21, trim)
    for y in range(18, 39, 4):
        c.box(330, y, 3, 1, face)
    for y in range(16, 40):
        w = min(3, (y - 16) // 4)
        c.box(320 - w, y, 2 * w + 1, 1, ink)
        if y % 3 == 0:
            c.box(320 - w, y, w + 1, 1, "ffcf86")
    # Oriental Pearl and its two observation decks.
    x = 296
    c.box(x, 2, 1, 38, ink)
    c.box(x - 1, 14, 3, 24, ink)
    c.box(x, 16, 1, 23, trim)
    for j in range(6):
        for sign in (-1, 1):
            c.box(x + sign * (j + 1), 30 + 2 * j, 2, 2, ink)
    for y, r in [(10, 1), (17, 3), (29, 5)]:
        c.disk(x, y, r, ink)
        c.disk(x, y - 1, max(1, r - 1), "ff6086")
        c.box(x - r, y, 2 * r + 1, 1, ink)
        c.box(x - r + 1, y, r + 1, 1, trim)
        c.box(x - r + 2, y - r + 1, 2, 1, "ffe7ab")
    c.box(x, 2, 1, 1, "ff6b7c")


def tree(c, x, y, size, season, festive=False):
    shade, base, mid, light, bright = FOLIAGE[season]
    rng = Random(x * 257 + y)
    c.box(x - 2, y - size, 5, size, "352940")
    c.box(x, y - size, 2, size, "82465c")
    for n in range(4):
        r = round(size * (0.5 - n * 0.068))
        cy = y - size // 3 - n * size // 4
        if season == "winter":
            for j in range(r + 1):
                w = round(j * 0.94)
                c.box(x - w, cy - r + j, w * 2 + 1, 2, shade)
                if j < r - 1:
                    c.box(
                        x - w, cy - r + j, w * 2 + 1, 1, base if j > r * 0.68 else mid
                    )
                if j < r * 0.6:
                    c.box(x - w, cy - r + j, w * 2 + 1, 1, light)
                    c.box(x - w, cy - r + j, 1 + w, 1, bright)
                if festive and j % 4 == 1:
                    c.box(
                        x + rng.randint(-w, w),
                        cy - r + j,
                        2,
                        2,
                        rng.choice(("ff6561", "ffcc55", "4eeddb")),
                    )
        else:
            for sign in (-1, 1, 0):
                xx, yy = x + sign * r // 2, cy + (2 if sign else 0)
                c.disk(xx, yy, r // 2 + 1, shade)
                c.disk(xx, yy - 1, r // 2, base)
                c.disk(xx - 1, yy - 2, r // 2 - 1, mid)
                c.box(xx - r // 3, yy - r // 2 - 1, r // 2, 2, light)
                c.box(xx, yy - r // 2 - 2, 2, 1, bright)
    if festive:
        c.box(x - 3, cy - r - 1, 7, 2, "ffba44")
        c.box(x - 1, cy - r - 3, 3, 6, "ffe779")


def skyline(weekly, today, dark):
    c, lights, flecks = Canvas(), Canvas(), Canvas()
    rng = Random(139)
    season, event = season_for(today), festival(today)
    bands = (
        ["141c49", "202c65", "333e88", "514fa2", "7b5ba3", "b3669b", "ef8c9e", "ffb697"]
        if dark
        else [
            "6aa7e3",
            "83bbec",
            "a3c8e9",
            "d1c8e9",
            "ffb8a7",
            "ffc394",
            "ffd99b",
            "ffe8a5",
        ]
    )
    for j, color in enumerate(bands):
        c.box(0, 6 * j, 448, 6, color)
    c.disk(251, 15, 11, "5960a6" if dark else "ffd091")
    c.disk(251, 15, 8, "fff6bd")
    if dark:
        c.disk(254, 13, 7, "5960a6")
    for x, y in [(2, 16), (148, 7), (211, 24), (284, 10), (367, 20), (421, 10)]:
        for j, w in enumerate([5, 10, 14, 19, 28]):
            c.box(x - w, y + j, 2 * w, 1, "a274b0" if dark else "fff0cc")
        c.box(x - 15, y + 6, 19, 1, "e18eb8" if dark else "fff4ce")
    for _ in range(40):
        x, y = rng.randrange(448), rng.randrange(26)
        flecks.box(x, y, 1, 1, "fff5d4")
    for _ in range(68):
        x, h = rng.randrange(448), rng.randrange(5, 18)
        c.box(x, 41 - h, rng.randrange(3, 11), h, bands[4] if dark else "cc87a0")
    # Each foreground building belongs to the week underneath it. Saturate
    # extreme weeks gently to leave space for the architectural landmarks.
    for i, count in enumerate(weekly):
        x = (51 + 15 * i) // 2
        rows = min(9, round(log2(count + 1) * 1.15))
        top = 39 - rows * 2
        ink, front = ("1c244f", "333775") if dark else ("624e7b", "987099")
        c.box(x, top, 7, 43 - top, ink)
        c.box(x, top, 5, 43 - top, front)
        c.box(x + 1, top - 1, 3, 1, ink)
        for j in rng.sample(range(rows * 2), rows):
            color = rng.choice(("ffb579", "ffe39c", "8eddda", "fea1ad"))
            dest = lights if j % 5 == 2 else c
            dest.box(x + 1 + (j % 2) * 3, 39 - (j // 2) * 2, 2, 1, color)
    landmarks(c, dark)
    for j in range(0, 448, 2):
        c.disk(j, 42, rng.randint(1, 3), "193047" if dark else "493958")
    for x, y, s in [
        (4, 46, 27),
        (21, 47, 18),
        (37, 45, 11),
        (408, 46, 11),
        (422, 47, 19),
        (441, 47, 30),
    ]:
        tree(c, x, y, s, season, event == "christmas")
    if event == "new-year":
        for cx, cy in [(198, 12), (272, 10), (381, 11)]:
            for vx, vy in [
                (-1, -1),
                (1, -1),
                (-1, 1),
                (1, 1),
                (0, -1),
                (0, 1),
                (-1, 0),
                (1, 0),
            ]:
                for n in (3, 5, 7):
                    lights.box(
                        cx + vx * n, cy + vy * n, 2, 2, "ffdf73" if n != 5 else "ff716e"
                    )
    return f'<g transform="scale(2)">{c}<g class="lights">{lights}</g><g class="weather">{flecks}</g></g>'
