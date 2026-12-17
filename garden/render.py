"""Render the public contribution calendar as a four-season rooftop garden."""

import argparse
from datetime import datetime
from pathlib import Path
from random import Random
from xml.etree import ElementTree
from zoneinfo import ZoneInfo

from activity import fetch_calendar
from pixels import Canvas
from skyline import FOLIAGE, season_for, skyline
from visitors import visitors

MONTHS = [
    "JAN",
    "FEB",
    "MAR",
    "APR",
    "MAY",
    "JUN",
    "JUL",
    "AUG",
    "SEP",
    "OCT",
    "NOV",
    "DEC",
]
THEMES = ("light", "dark")
INK = "14263b"
PLANTS = (
    [
        "...........",
        "...........",
        "...........",
        "...........",
        "...........",
        "...........",
        "...........",
        "...........",
        "...ss......",
        ".......s...",
        "...........",
    ],
    [
        "...........",
        "...........",
        "...........",
        ".......lll.",
        "......lggg.",
        ".lllg.ggg..",
        ".gggggg....",
        "..gggg.....",
        ".....g.....",
        ".....g.....",
        "...........",
    ],
    [
        "...........",
        "....ll.....",
        "...lhlg....",
        "...lllg....",
        "....lg.....",
        ".lll.g.lll.",
        "lhhlgglhhlg",
        ".llggggllg.",
        "..ggglggg..",
        "....glg....",
        "...........",
    ],
    [
        "....yyy....",
        "...yhhhyy..",
        "..yhyhyyy..",
        "...yyyyy...",
        "....ooo....",
        ".lll.l.lll.",
        "lhlggllhhlg",
        ".llgglglgg.",
        "...gglgg...",
        ".....l.....",
        "...........",
    ],
    [
        "..rr...rr..",
        ".rhhrrrrhr.",
        "..rryyrrr..",
        ".rryyyyyrr.",
        ".orrryrrro.",
        "..oorrrro..",
        "ll...l...ll",
        "lhlgglgghll",
        ".llgglgllg.",
        "..ggglggg..",
        ".....l.....",
    ],
)


def tiles():
    """Make one small reusable sprite per native GitHub activity level."""
    defs = []
    for index, plant in enumerate(PLANTS):
        colors = {
            "s": "395365",
            "g": "46be96",
            "l": "91eea5",
            "h": "fff7ba",
            "y": "ffcb43",
            "o": "f08045",
            "r": "ff6768",
        }
        if index == 1:
            colors.update(g="42ab8b", l="72dca7")
        if index == 2:
            colors.update(l="c3ed64", g="76c847")
        tile = Canvas()
        tile.box(
            0, 0, 13, 13, ("203948", "164744", "215949", "515036", "643e43")[index]
        )
        tile.sprite(1, 1, plant, colors)
        defs.append(f'<g id="plant{index}">{tile}</g>')
    return "<defs>" + "".join(defs) + "</defs>"


def plant_at(x, y, level):
    return f'<use href="#plant{level}" x="{x}" y="{y}"/>'


def beds(days, night):
    """Sunday is row zero. Empty spaces beyond today's date stay unplanted."""
    c = Canvas()
    c.box(0, 84, 896, 134, "0f2135" if night else "172c3d")
    c.box(0, 84, 896, 2, "557494" if night else "ada69c")
    for row, text in [(1, "MON"), (3, "WED"), (5, "FRI")]:
        c.label(21, 111 + 15 * row, text, "b7d1dc")
    streak = 0
    last_month = -3
    for i, day in enumerate(days):
        col, row = divmod(i, 7)
        x, y = 52 + 15 * col, 108 + 15 * row
        if (day.date.day == 1 or i == 0) and col - last_month >= 2 and col < 52:
            c.label(x, 94, MONTHS[day.date.month - 1], "d1e5df")
            last_month = col
        streak = streak + 1 if day.count else 0
        c.items.append(
            f"<g><title>{day.date} · {day.count}</title>{plant_at(x, y, day.level)}</g>"
        )
        if streak and streak % 7 == 0:
            c.items.append(
                f'<g class="rare" transform="translate({x + 7} {y - 1})">'
                '<path fill="#65ecff" d="M2 0h2v2h2v2H4v2H2V4H0V2h2Z"/>'
                '<path fill="white" d="M2 2h2v2H2Z"/></g>'
            )
    return str(c)


def caption(total):
    # A stepped, dark extrusion keeps the lettering legible against both skies.
    c = Canvas()
    text = f"{total:,}"
    left = 69
    for word, x, y, scale in [
        (text, left, 16, 5),
        ("CONTRIBUTIONS", left + 30 * len(text) + 9, 26, 3),
    ]:
        outline = Canvas()
        outline.label(x, y, word, "272044", scale)
        c.items.append(f'<g stroke="#272044" stroke-width="4">{outline}</g>')
        c.items.append(
            f'<g stroke="#272044" stroke-width="4" transform="translate(1 3)">{outline}</g>'
        )
        c.label(x, y, word, "fff1bd" if word == text else "fffbdf", scale)
    return str(c)


def path_and_borders(season, night):
    rng = Random(27)
    c = Canvas()
    c.box(0, 214, 896, 30, "3b3958" if night else "955c66")
    c.box(0, 214, 896, 3, "77759c" if night else "e39a76")
    c.box(0, 218, 896, 2, "20223f" if night else "6d4156")
    for j in range(2):
        for i in range(-1, 25):
            x, y = 38 * i + (j % 2) * 18, 220 + 11 * j
            base = rng.choice(
                ("424366", "534d73", "514969")
                if night
                else ("b9756e", "d98e76", "c78473")
            )
            c.box(x, y, 36, 10, base)
            c.box(x + 2, y, 32, 1, "7278a4" if night else "f5b388")
            c.box(
                x + rng.randrange(3, 23), y + 4, 7, 2, "3a395d" if night else "ad6c6b"
            )
    # The planting key sits in a wooden frame on the path.
    c.box(599, 217, 247, 25, INK)
    c.box(602, 219, 241, 1, "617582")
    c.label(615, 226, "LESS", "c9dbe3")
    for j in range(5):
        c.items.append(plant_at(651 + j * 17, 223, j))
    c.label(743, 226, "MORE", "c9dbe3")
    c.box(778, 222, 1, 15, "60878f")
    c.sprite(
        787,
        224,
        [
            "....aa....",
            "....aa....",
            "...aaaa...",
            "..aawwaa..",
            "aaawwwwaaa",
            "..aawwaa..",
            "...aaaa...",
            "....aa....",
            "....aa....",
        ],
        {"a": "62ecff", "w": "ffffff"},
    )
    c.label(803, 226, "7 DAYS", "e1fffd")
    # Garden lamps and seasonal foliage stay outside the calendar.
    shade, low, mid, high, tip = FOLIAGE[season]
    for side in [0, 1]:
        x = 875 if side else 9
        c.box(x + 3, 153, 5, 70, INK)
        c.box(x + 4, 157, 1, 56, "928399")
        c.box(x - 1, 139, 13, 25, INK)
        c.box(x - 3, 139, 17, 3, "384969")
        c.box(x + 1, 136, 9, 3, "61749b")
        c.box(x + 4, 132, 3, 5, "ffd082")
        c.box(x + 1, 144, 9, 15, "ffa054")
        c.box(x + 2, 144, 6, 12, "ffefb2")
        c.box(x - 2, 160, 15, 2, "88526a")
        for j in range(16):
            center = (888 if side else 6) + rng.randrange(-6, 8)
            y = 95 + j * 10
            for r, color in [(9, shade), (7, low), (5, mid)]:
                if 128 < y < 169:
                    continue
                c.disk(center, y, r, color)
            if not 128 < y < 169:
                c.box(center - 3, y - 5, 6, 2, high)
                c.box(center - 1, y - 6, 3, 1, tip)
        for j in range(6):
            x = 893 - 7 * j if side else 7 * j
            y = 225 + rng.randrange(9)
            c.disk(x, y + 8, 13, shade)
            c.disk(x, y, 9, low)
            c.disk(x - 2, y - 2, 6, mid)
            c.box(x - 6, y - 8, 9, 4, high)
            c.box(x - 4, y - 9, 6, 2, tip)
    return str(c)


def render(days, today, *, dark, animated):
    season = season_for(today)
    weekly = [sum(d.count for d in days[i : i + 7]) for i in range(0, len(days), 7)]
    total = sum(weekly)
    css, actors = visitors(animated)
    style = ""
    if animated:
        style = (
            """<style>
@media (prefers-reduced-motion: no-preference) {
.lights {animation: glow 6s steps(3) infinite alternate}
.weather {animation: drift 7s steps(13) infinite}
.rare {animation: glow 2s steps(3) infinite alternate}
@keyframes glow {from {opacity:.55} to {opacity:1}}
@keyframes drift {from {transform:translate(-1px,-4px);opacity:0} 30%,65% {opacity:1} to {transform:translate(4px,10px);opacity:0}}
"""
            + css
            + "\n}</style>"
        )
    return "\n".join(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 896 244" width="1792" height="488" shape-rendering="crispEdges" role="img">',
            f"<title>Shanghai · {total:,} contributions · {days[0].date} – {days[-1].date}</title>",
            f"<desc>{season.title()} in Shanghai. Each column is a week. Plants show the GitHub contribution level. A star marks each seven-day streak.</desc>",
            style,
            tiles(),
            skyline(weekly, today, dark),
            caption(total),
            beds(days, dark),
            path_and_borders(season, dark),
            actors,
            "</svg>",
            "",
        ]
    )


def generate(days, today, output):
    output.mkdir(exist_ok=True, parents=True)
    for theme in THEMES:
        for animated in (True, False):
            name = theme + ("" if animated else "-still") + ".svg"
            svg = render(days, today, dark=theme == "dark", animated=animated)
            ElementTree.fromstring(svg)
            (output / name).write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    days = fetch_calendar()
    print(
        f"{days[0].date} – {days[-1].date}: {len(days)} days, {sum(d.count for d in days)} contributions"
    )
    generate(days, datetime.now(ZoneInfo("Asia/Shanghai")).date(), args.output)
