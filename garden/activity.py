"""Read the public GitHub contribution calendar without authentication.

Only aggregate daily counts are retained. Repository names and commit details are
never requested or written by this module.
"""

from __future__ import annotations

import datetime as dt
import itertools
import re
import time
from dataclasses import dataclass
from html.parser import HTMLParser
from urllib.error import URLError
from urllib.request import Request, urlopen

PUBLIC_CALENDAR_URL = "https://github.com/users/DipsySu/contributions"
_MAX_AGE_DAYS = 1
_MINIMUM_DAYS = 365
_TOOLTIP_COUNT = re.compile(
    r"^(?:(?P<count>[0-9,]+) contributions?|No contributions) on "
)


@dataclass(frozen=True)
class Day:
    date: dt.date
    count: int
    level: int


class _CalendarParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.cells: dict[str, tuple[dt.date, int]] = {}
        self.tooltips: dict[str, str] = {}
        self._tooltip_for: str | None = None
        self._tooltip_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "td" and values.get("data-date") and values.get("data-level"):
            try:
                day = dt.date.fromisoformat(values["data-date"])
                level = int(values["data-level"])
            except (TypeError, ValueError) as exc:
                raise ValueError("invalid contribution-calendar day") from exc
            cell_id = values.get("id")
            if not cell_id or not 0 <= level <= 4:
                raise ValueError("invalid contribution-calendar cell")
            if cell_id in self.cells:
                raise ValueError("duplicate contribution-calendar cell")
            self.cells[cell_id] = (day, level)
        elif tag == "tool-tip" and values.get("for"):
            self._tooltip_for = values["for"]
            self._tooltip_text = []

    def handle_data(self, data: str) -> None:
        if self._tooltip_for:
            self._tooltip_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "tool-tip" and self._tooltip_for:
            self.tooltips[self._tooltip_for] = "".join(self._tooltip_text).strip()
            self._tooltip_for = None
            self._tooltip_text = []


def _count_from_tooltip(text: str) -> int:
    match = _TOOLTIP_COUNT.match(text)
    if not match:
        raise ValueError("invalid contribution-calendar tooltip")
    return int(match.group("count").replace(",", "")) if match.group("count") else 0


def parse_calendar(html: str) -> list[Day]:
    """Parse a GitHub public calendar fragment into chronologically sorted days."""
    parser = _CalendarParser()
    parser.feed(html)
    parser.close()
    days: list[Day] = []
    seen_dates: set[dt.date] = set()
    for cell_id, (day, level) in parser.cells.items():
        if cell_id not in parser.tooltips:
            raise ValueError("missing contribution-calendar tooltip")
        if day in seen_dates:
            raise ValueError("duplicate contribution-calendar date")
        seen_dates.add(day)
        days.append(Day(day, _count_from_tooltip(parser.tooltips[cell_id]), level))
    if not days:
        raise ValueError("no contribution-calendar days found")
    return sorted(days, key=lambda entry: entry.date)


def _validate_calendar(days: list[Day], today: dt.date | None = None) -> None:
    if len(days) < _MINIMUM_DAYS or len(days) > 371:
        raise ValueError("unexpected contribution-calendar length")
    if days[0].date.weekday() != 6:
        raise ValueError("contribution-calendar must start on Sunday")
    for previous, current in itertools.pairwise(days):
        if current.date - previous.date != dt.timedelta(days=1):
            raise ValueError("contribution-calendar dates are not contiguous")
    if any(bool(day.level) != bool(day.count) for day in days):
        raise ValueError("contribution count and level disagree")
    reference = today or dt.datetime.now(dt.UTC).date()
    if days[-1].date < reference - dt.timedelta(days=_MAX_AGE_DAYS):
        raise ValueError("contribution-calendar is stale")
    if days[-1].date > reference + dt.timedelta(days=1):
        raise ValueError("contribution-calendar is from the future")


def fetch_calendar(
    url: str = PUBLIC_CALENDAR_URL, *, retries: int = 2, timeout: int = 20
) -> list[Day]:
    """Fetch and validate GitHub's public contribution calendar.

    A failed or incomplete response raises ``RuntimeError`` so callers can keep
    the prior rendered asset instead of publishing an empty calendar.
    """
    request = Request(
        url,
        headers={
            "User-Agent": "DipsySu-profile-garden/1.0",
            "Accept-Language": "en-US",
        },
    )
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            with urlopen(request, timeout=timeout) as response:
                if response.status != 200:
                    raise RuntimeError(f"GitHub returned HTTP {response.status}")
                days = parse_calendar(response.read().decode("utf-8"))
            _validate_calendar(days)
            return days
        except (OSError, UnicodeDecodeError, URLError, ValueError, RuntimeError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(1 + attempt)
    raise RuntimeError(
        "could not fetch a complete public contribution calendar"
    ) from last_error
