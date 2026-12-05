"""Which phone notifications to send today. Pure: no web, no database, easy to test.

Three kinds, all in Israel time:
- week:     on Sunday (the first day of the week in Israel), the birthdays from today to Saturday
- month:    on the 1st, every birthday this month
- tomorrow: every day, one notification for each birthday tomorrow, with the gift's status

Each notice has a `key` (kind + date + person). The backend remembers which keys it already
sent to a user, so a second run on the same day sends nothing twice.
"""

from dataclasses import dataclass
from datetime import date, timedelta

from .birthdays import birthday_in_year

APP_URL = "https://giftwise.streamlit.app/?embed=true&intro=seen"

GIFT_WORDS = {
    "purchased": "bought",
    "given": "given",
    "planned": "planned",
    "idea": "an idea",
}


@dataclass(frozen=True)
class Someone:
    """What a notice needs to know about one person."""

    id: int
    name: str
    birthday: date
    gift_title: str | None = None  # the most advanced gift for this year, if any
    gift_status: str | None = None


@dataclass(frozen=True)
class Notice:
    kind: str  # week | month | tomorrow
    key: str  # unique per user: never sent twice
    title: str
    body: str
    url: str = APP_URL


def _when(day: date) -> str:
    return f"{day:%a} {day.day}"  # "Tue 8"


def _names(items: list[tuple[date, Someone]], with_day: bool) -> str:
    parts = [f"{p.name} ({_when(d)})" if with_day else f"{p.name} ({d.day})" for d, p in items]
    return ", ".join(parts)


def _in_range(people: list[Someone], first: date, last: date) -> list[tuple[date, Someone]]:
    """Each person whose birthday falls between first and last (inclusive), soonest first."""
    found = []
    for person in people:
        for year in {first.year, last.year}:
            day = birthday_in_year(person.birthday, year)
            if first <= day <= last:
                found.append((day, person))
    return sorted(found, key=lambda item: (item[0], item[1].name, item[1].id))


def notices_for(people: list[Someone], today: date) -> list[Notice]:
    notices: list[Notice] = []

    if today.weekday() == 6:  # Sunday
        saturday = today + timedelta(days=6)
        week = _in_range(people, today, saturday)
        if week:
            notices.append(
                Notice(
                    kind="week",
                    key=f"week:{today.isoformat()}",
                    title="🎂 Birthdays this week",
                    body=_names(week, with_day=True),
                )
            )

    if today.day == 1:
        next_month = (today.replace(day=28) + timedelta(days=4)).replace(day=1)
        month = _in_range(people, today, next_month - timedelta(days=1))
        if month:
            notices.append(
                Notice(
                    kind="month",
                    key=f"month:{today:%Y-%m}",
                    title=f"📅 {today:%B} birthdays",
                    body=_names(month, with_day=False),
                )
            )

    tomorrow = today + timedelta(days=1)
    for day, person in _in_range(people, tomorrow, tomorrow):
        if person.gift_title:
            gift = f"Gift: {person.gift_title} ({GIFT_WORDS.get(person.gift_status, 'saved')})"
        else:
            gift = "No gift yet: open GiftWise for ideas."
        notices.append(
            Notice(
                kind="tomorrow",
                key=f"tomorrow:{day.isoformat()}:{person.id}",
                title=f"Tomorrow is {person.name}'s birthday 🎁",
                body=gift,
            )
        )
    return notices
