"""'Today' is the user's day, not the server's (the server runs on UTC)."""

from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest

import app.main as main


class FrozenDatetime(datetime):
    """22:42 UTC on 5 December: already 00:42 on 6 December in Israel."""

    @classmethod
    def now(cls, tz=None):
        moment = datetime(2026, 12, 5, 22, 42, tzinfo=UTC)
        return moment.astimezone(tz) if tz else moment.replace(tzinfo=None)


@pytest.fixture(autouse=True)
def late_evening(monkeypatch):
    monkeypatch.setattr(main, "datetime", FrozenDatetime)


def test_default_is_israel_not_the_servers_utc():
    assert main.get_today().isoformat() == "2026-12-06"


@pytest.mark.parametrize(
    ("tz", "day"),
    [("Asia/Jerusalem", "2026-12-06"), ("America/New_York", "2026-12-05"), ("UTC", "2026-12-05")],
)
def test_the_users_time_zone(tz, day):
    assert main.get_today(tz).isoformat() == day


def test_an_unknown_zone_falls_back_to_the_default():
    assert main.get_today("Mars/Olympus").isoformat() == "2026-12-06"
    assert main.get_today("../../etc/passwd").isoformat() == "2026-12-06"


def test_the_default_zone_is_israel():
    assert main.DEFAULT_TIMEZONE == ZoneInfo("Asia/Jerusalem")
