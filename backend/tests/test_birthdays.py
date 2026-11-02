"""Upcoming birthdays: date arithmetic and the /people/upcoming endpoint.

conftest pins 'today' to 1 November 2026.
"""

from datetime import date

import pytest

from app.birthdays import birthday_in_year, next_birthday
from tests.conftest import client_for

# ---------- pure date logic ----------


@pytest.mark.parametrize(
    ("birthday", "today", "expected"),
    [
        (date(1998, 11, 13), date(2026, 11, 1), date(2026, 11, 13)),  # later this year
        (date(1998, 11, 1), date(2026, 11, 1), date(2026, 11, 1)),  # today counts
        (date(1998, 10, 31), date(2026, 11, 1), date(2027, 10, 31)),  # passed -> next year
        (date(2000, 1, 5), date(2026, 12, 20), date(2027, 1, 5)),  # across New Year
        (date(2000, 2, 29), date(2026, 11, 1), date(2027, 2, 28)),  # leap day, non-leap year
        (date(2000, 2, 29), date(2027, 11, 1), date(2028, 2, 29)),  # leap day, leap year
    ],
)
def test_next_birthday(birthday, today, expected):
    assert next_birthday(birthday, today) == expected


def test_birthday_in_year_keeps_ordinary_dates():
    assert birthday_in_year(date(1990, 7, 4), 2026) == date(2026, 7, 4)


# ---------- endpoint ----------


def test_upcoming_lists_soonest_first_with_age(client, make_person):
    make_person(name="Later", birthday="1990-11-25")
    make_person(name="Soon", birthday="1998-11-13")
    make_person(name="Today", birthday="2000-11-01")
    make_person(name="Far", birthday="1995-06-01")  # outside 30 days
    make_person(name="No birthday")

    response = client.get("/people/upcoming")
    assert response.status_code == 200
    rows = [
        (r["person"]["name"], r["next_birthday"], r["days_until"], r["turning"])
        for r in response.json()
    ]
    assert rows == [
        ("Today", "2026-11-01", 0, 26),
        ("Soon", "2026-11-13", 12, 28),
        ("Later", "2026-11-25", 24, 36),
    ]


def test_upcoming_respects_days_parameter(client, make_person):
    make_person(name="Soon", birthday="1998-11-13")
    make_person(name="Later", birthday="1990-11-25")
    names = [r["person"]["name"] for r in client.get("/people/upcoming?days=14").json()]
    assert names == ["Soon"]


def test_upcoming_empty(client):
    assert client.get("/people/upcoming").json() == []


@pytest.mark.parametrize("days", [0, 367, "soon"])
def test_upcoming_rejects_bad_days(client, days):
    assert client.get(f"/people/upcoming?days={days}").status_code == 422


def test_upcoming_wraps_around_new_year(db_url):
    with client_for(db_url, today=date(2026, 12, 20)) as client:
        client.post(
            "/people", json={"name": "Jan", "relationship": "friend", "birthday": "2000-01-05"}
        )
        rows = client.get("/people/upcoming").json()
    assert [(r["next_birthday"], r["days_until"], r["turning"]) for r in rows] == [
        ("2027-01-05", 16, 27)
    ]


def test_upcoming_leap_day_birthday_in_non_leap_year(db_url):
    with client_for(db_url, today=date(2027, 2, 20)) as client:
        client.post(
            "/people", json={"name": "Leap", "relationship": "family", "birthday": "2000-02-29"}
        )
        rows = client.get("/people/upcoming").json()
    assert [(r["next_birthday"], r["days_until"]) for r in rows] == [("2027-02-28", 8)]
