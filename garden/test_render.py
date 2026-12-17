import unittest
from datetime import date, timedelta
from unittest.mock import patch
from xml.etree import ElementTree as ET

import publish
from activity import Day
from render import render
from skyline import festival, season_for


def calendar():
    start = date(2025, 12, 14)
    return [Day(start + timedelta(days=i), i % 5 + 1, i % 4 + 1) for i in range(369)]


class GardenTests(unittest.TestCase):
    def test_layout_preserves_every_day_and_partial_week(self):
        days = calendar()
        days[10] = Day(days[10].date, 0, 0)
        svg = render(days, days[-1].date, dark=False, animated=False)
        root = ET.fromstring(svg)
        self.assertIn(f"{sum(d.count for d in days):,}", root[0].text)
        cells = [g for g in root.findall("./{*}g") if g.find("{*}title") is not None]
        self.assertEqual(len(cells), len(days))
        for i, (cell, day) in enumerate(zip(cells, days)):
            self.assertEqual(cell[0].text, f"{day.date} · {day.count}")
            self.assertEqual(cell[1].get("href"), f"#plant{day.level}")
            self.assertEqual(int(cell[1].get("x")), 52 + i // 7 * 15)
            self.assertEqual(int(cell[1].get("y")), 108 + i % 7 * 15)
        self.assertEqual(svg.count('class="rare"'), 10 // 7 + (len(days) - 11) // 7)
        self.assertIn("bot-patrol", svg)
        for forbidden in ("<style>", "snake-visitor", "script>", 'href="http'):
            self.assertNotIn(forbidden, svg)

    def test_calendar_changes(self):
        seasons = [season_for(date(2027, m, 1)) for m in (3, 6, 9, 12)]
        self.assertEqual(seasons, ["spring", "summer", "autumn", "winter"])
        self.assertEqual(festival(date(2027, 2, 5)), "new-year")
        self.assertEqual(festival(date(2027, 2, 6)), "new-year")
        self.assertEqual(festival(date(2027, 2, 21)), "")
        self.assertEqual(festival(date(2027, 12, 25)), "christmas")

    def test_animated_versions(self):
        days = calendar()
        for dark in (False, True):
            svg = render(days, date(2027, 2, 6), dark=dark, animated=True)
            ET.fromstring(svg)
            self.assertIn("prefers-reduced-motion", svg)
            self.assertIn("snake-track", svg)
            self.assertIn("bot-patrol", svg)
            self.assertNotIn("<script", svg)
            self.assertNotIn('href="http', svg)

    @patch("publish.github")
    def test_identical_tree_does_not_create_a_commit(self, github):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        github.side_effect = [
            [{"ref": "refs/heads/garden-art", "object": {"sha": "head"}}],
            {"tree": {"sha": "old"}},
            {"sha": "old"},
        ]
        with TemporaryDirectory() as output:
            for name in publish.FILES:
                (Path(output) / name).write_text("<svg/>")
            publish.publish(Path(output))
        self.assertEqual(github.call_count, 3)
