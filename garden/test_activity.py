import datetime as dt
import unittest

from activity import Day, _validate_calendar, parse_calendar


def calendar_html(days: list[tuple[dt.date, int, int]]) -> str:
    rows = []
    for index, (date, count, level) in enumerate(days):
        identifier = f"day-{index}"
        label = f"{count} contributions" if count else "No contributions"
        rows.append(
            f'<td id="{identifier}" data-date="{date}" data-level="{level}"></td>'
            f'<tool-tip for="{identifier}">{label} on January 1st.</tool-tip>'
        )
    return "".join(rows)


class CalendarParsingTests(unittest.TestCase):
    def test_sorts_days_and_reads_counts_from_tooltips(self) -> None:
        days = [
            (dt.date(2026, 1, 5), 12, 2),
            (dt.date(2026, 1, 4), 0, 0),
        ]
        self.assertEqual(
            parse_calendar(calendar_html(days)),
            [Day(dt.date(2026, 1, 4), 0, 0), Day(dt.date(2026, 1, 5), 12, 2)],
        )

    def test_rejects_missing_tooltip(self) -> None:
        with self.assertRaisesRegex(ValueError, "tooltip"):
            parse_calendar('<td id="a" data-date="2026-01-04" data-level="0"></td>')

    def test_rejects_invalid_level(self) -> None:
        with self.assertRaisesRegex(ValueError, "cell"):
            parse_calendar('<td id="a" data-date="2026-01-04" data-level="5"></td>')

    def test_calendar_validation_checks_dates_and_freshness(self) -> None:
        start = dt.date(2025, 12, 14)
        complete = [
            Day(start + dt.timedelta(days=index), index % 5, index % 5)
            for index in range(369)
        ]
        _validate_calendar(complete, today=complete[-1].date)
        with self.assertRaisesRegex(ValueError, "contiguous"):
            _validate_calendar(complete[:2] + complete[3:], today=complete[-1].date)
        with self.assertRaisesRegex(ValueError, "stale"):
            _validate_calendar(complete, today=complete[-1].date + dt.timedelta(days=8))


if __name__ == "__main__":
    unittest.main()
