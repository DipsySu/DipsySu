"""Draw the profile window from a public GitHub contribution calendar."""

import argparse
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree
from zoneinfo import ZoneInfo

import window
from activity import fetch_calendar
from skyline import atmosphere, festival, garden, season_for
from visitors import visitors

THEMES = ("light", "dark")
WEATHER = """
.drift {animation: float-down 8s steps(18) infinite}
.slow {animation-duration: 12s; animation-delay: -5s}
@keyframes float-down {
  from {transform: translate(0,-6px); opacity: 0}
  20%,70% {opacity: .9}
  to {transform: translate(7px,12px); opacity: 0}
}
"""


def weekly_counts(days):
    return [sum(d.count for d in days[i : i + 7]) for i in range(0, len(days), 7)]


def render(days, today, *, dark, animated):
    season, holiday = season_for(today), festival(today)
    css, actors = visitors(animated)
    style = ""
    if animated:
        style = (
            "<style>\n@media (prefers-reduced-motion: no-preference) {\n"
            + window.CSS
            + WEATHER
            + css
            + "\n}\n</style>"
        )
    window.reset(dark)
    window.sky()
    window.city(weekly_counts(days))
    garden(days, season, holiday)
    atmosphere(season, holiday)
    window.parts.append(actors)
    window.room()
    window.logo()
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {window.W} {window.H}" width="{window.W * 3}" height="{window.H * 3}" shape-rendering="crispEdges" role="img">',
            "<title>Dipsy Su</title>",
            "<desc>橘猫在窗边看船。窗外的楼和花草随着代码贡献生长。</desc>",
            style,
            *window.parts,
            "</svg>",
            "",
        ]
    )


def generate(days, today, output):
    output.mkdir(exist_ok=True, parents=True)
    for theme in THEMES:
        for animated in (True, False):
            name = "window-" + theme + ("" if animated else "-still") + ".svg"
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
