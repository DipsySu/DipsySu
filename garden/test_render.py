import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from xml.etree import ElementTree as ET

import publish
from activity import Day
from render import generate, render, weekly_counts
from skyline import festival, season_for


def calendar():
    start = date(2025, 12, 14)
    return [Day(start + timedelta(days=i), i % 5 + 1, i % 4 + 1) for i in range(369)]


class GardenTests(unittest.TestCase):
    def test_weekly_totals_include_the_partial_week(self):
        days = calendar()
        weeks = weekly_counts(days)
        self.assertEqual(len(weeks), 53)
        self.assertEqual(sum(weeks), sum(d.count for d in days))
        self.assertEqual(weeks[-1], sum(d.count for d in days[-5:]))

    def test_the_window_reacts_to_activity_without_a_second_calendar(self):
        days = calendar()
        when = days[-1].date

        def still():
            return render(days, when, dark=True, animated=False)

        original = still()
        self.assertNotIn("<text", original)
        self.assertNotIn("CONTRIBUTIONS", original)
        self.assertNotIn("plant0", original)
        self.assertIn('class="boat"', original)
        self.assertIn('class="eyes"', original)
        self.assertIn('class="steam"', original)
        self.assertIn("#51dbff", original)
        days[-1] = Day(when, 0, 0)
        self.assertNotIn("#51dbff", still())
        before = still()
        days[0] = Day(days[0].date, 157, 4)
        self.assertNotEqual(still(), before)
        # A prior render in another mode must not leak its theme or motion.
        render(days, when, dark=False, animated=True)
        days[:] = calendar()
        self.assertEqual(still(), original)

    def test_published_assets_match_all_four_outputs(self):
        days = calendar()
        with TemporaryDirectory() as folder:
            output = Path(folder)
            generate(days, days[-1].date, output)
            self.assertEqual({p.name for p in output.iterdir()}, set(publish.FILES))
            for name in publish.FILES:
                svg = (output / name).read_text()
                root = ET.fromstring(svg)
                self.assertEqual(root.get("viewBox"), "0 0 448 182")
                self.assertEqual(root[0].text, "Dipsy Su")
                self.assertIn("bot-patrol", svg)
                self.assertNotIn("<script", svg)
                self.assertNotIn('href="http', svg)
                if "-still" in name:
                    self.assertNotIn("<style>", svg)
                    self.assertNotIn("snake-visitor", svg)
                    self.assertNotIn("bot-water", svg)
                else:
                    self.assertIn("prefers-reduced-motion", svg)
                    self.assertIn("snake-visitor", svg)
                    self.assertIn("bot-water", svg)

    def test_calendar_changes(self):
        seasons = [season_for(date(2027, m, 1)) for m in (3, 6, 9, 12)]
        self.assertEqual(seasons, ["spring", "summer", "autumn", "winter"])
        self.assertEqual(festival(date(2027, 2, 5)), "new-year")
        self.assertEqual(festival(date(2027, 2, 6)), "new-year")
        self.assertEqual(festival(date(2027, 2, 21)), "")
        self.assertEqual(festival(date(2027, 12, 25)), "christmas")

    def test_seasons_and_holidays_change_the_art_itself(self):
        days = calendar()
        scenes = {
            render(days, date(2027, m, d), dark=True, animated=False)
            for m, d in ((3, 1), (6, 1), (9, 1), (12, 1), (12, 25), (2, 6))
        }
        self.assertEqual(len(scenes), 6)

    @patch("publish.github")
    def test_identical_tree_does_not_create_a_commit(self, github):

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
