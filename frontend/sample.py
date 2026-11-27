"""Sample people and gifts, so a new user can see GiftWise working in one click.

Birthdays are set relative to today, so there is always one coming up soon.
"""

from datetime import date, timedelta

NOTE = "Sample person: edit or delete me any time."


def _born(today: date, in_days: int, year: int) -> str:
    """A birthday that comes up `in_days` from today, in the given birth year."""
    day = today + timedelta(days=in_days)
    if (day.month, day.day) == (2, 29):
        day -= timedelta(days=1)
    return date(year, day.month, day.day).isoformat()


def sample_people(today: date) -> list[tuple[dict, list[dict]]]:
    """(person body, [gift bodies]) pairs, ready for the API."""
    return [
        (
            {
                "name": "Noa",
                "relationship": "friend",
                "birthday": _born(today, 4, 1998),
                "interests": ["yoga", "coffee"],
                "dislikes": ["candles"],
                "default_budget": 200,
                "notes": NOTE,
            },
            [
                {"title": "Cork yoga mat", "price": 150, "status": "purchased"},
                {"title": "Coffee tasting workshop", "price": 120, "status": "idea"},
            ],
        ),
        (
            {
                "name": "Avi",
                "relationship": "family",
                "birthday": _born(today, 19, 1991),
                "interests": ["football", "grilling"],
                "dislikes": [],
                "default_budget": 300,
                "notes": NOTE,
            },
            [{"title": "Maccabi Haifa jersey", "price": 250, "status": "planned"}],
        ),
        (
            {
                "name": "Maya",
                "relationship": "colleague",
                "birthday": _born(today, 120, 1996),
                "interests": ["reading", "plants"],
                "dislikes": ["chocolate"],
                "default_budget": 100,
                "notes": NOTE,
            },
            [
                {
                    "title": "The Midnight Library (book)",
                    "price": 80,
                    "status": "given",
                    "reaction": "loved",
                }
            ],
        ),
    ]
