"""The pure helpers: money, calendar files and sample data. No Streamlit, no backend."""

from datetime import UTC, date, datetime
from urllib.parse import unquote

import calendar_ics
import insights
import sample


def gift(status, price=100, year=2026, reaction=None, title="Gift"):
    return {
        "title": title,
        "status": status,
        "price": price,
        "reaction": reaction,
        "updated_at": f"{year}-05-01T10:00:00",
    }


# ---------- insights ----------


def test_spent_counts_bought_and_given_in_that_year_only():
    gifts = [
        gift("idea"),
        gift("planned"),
        gift("purchased"),
        gift("given"),
        gift("given", year=2025),
        gift("purchased", price=None),
    ]
    assert insights.spent_in(gifts, 2026) == 200
    assert insights.committed_in(gifts, 2026) == 300  # planned counts against a budget


def test_last_given_is_the_latest():
    old = {**gift("given", title="Old"), "updated_at": "2024-01-01T00:00:00"}
    new = {**gift("given", title="New"), "updated_at": "2025-01-01T00:00:00"}
    assert insights.last_given([old, new, gift("idea")])["title"] == "New"
    assert insights.last_given([gift("idea")]) is None


def test_checklist_follows_progress():
    assert [ok for _, ok in insights.checklist(False, [], [])] == [True, False, False]
    noa = {"birthday": "1998-12-01"}
    assert all(ok for _, ok in insights.checklist(True, [noa], [gift("idea")]))
    assert insights.checklist(True, [], [])[0][0] == "Sign in"


def test_year_summary():
    gifts = [gift("given", reaction="loved"), gift("given", reaction="meh"), gift("idea")]
    assert insights.year_summary(gifts, 2026) == {
        "year": 2026,
        "given": 2,
        "loved": 1,
        "spent": 200,
    }


def test_share_text_lists_open_ideas_and_what_is_taken():
    noa = {"name": "Noa", "birthday": "1998-12-01"}
    gifts = [gift("idea", 150, title="Mat"), gift("purchased", title="Mug")]
    text = insights.share_text(noa, gifts)
    assert text.splitlines() == [
        "🎁 Gift ideas for Noa (birthday 01 Dec)",
        "• Mat (~₪150)",
        "Already bought: Mug",
        "Sent from GiftWise",
    ]
    url = insights.whatsapp_url(text)
    assert url.startswith("https://wa.me/?text=") and unquote(url[20:]) == text


# ---------- calendar file ----------


def test_calendar_file_has_a_yearly_event_with_two_alerts():
    people = [
        {"id": 1, "name": "Noa, the best", "birthday": "1998-12-01"},
        {"id": 2, "name": "No birthday", "birthday": None},
    ]
    ics = calendar_ics.calendar_file(people, now=datetime(2026, 11, 27, 12, tzinfo=UTC))
    lines = ics.split("\r\n")
    assert lines[0] == "BEGIN:VCALENDAR" and lines[-2] == "END:VCALENDAR"
    assert ics.count("BEGIN:VEVENT") == 1  # nobody without a birthday
    assert "UID:giftwise-person-1@giftwise" in lines
    assert "DTSTART;VALUE=DATE:19981201" in lines
    assert "RRULE:FREQ=YEARLY" in lines
    assert "DTSTAMP:20261127T120000Z" in lines
    assert "SUMMARY:🎂 Noa\\, the best birthday" in lines  # comma escaped
    assert lines.count("TRIGGER:-P7D") == 1 and lines.count("TRIGGER:-P1D") == 1


def test_leap_day_birthday_is_kept_every_year():
    ics = calendar_ics.calendar_file([{"id": 3, "name": "Leo", "birthday": "2000-02-29"}])
    assert "DTSTART;VALUE=DATE:20000228" in ics


# ---------- sample data ----------


def test_sample_people_have_birthdays_coming_up():
    today = date(2026, 11, 27)
    people = sample.sample_people(today)
    assert [p["name"] for p, _ in people] == ["Noa", "Avi", "Maya"]
    noa_birthday = date.fromisoformat(people[0][0]["birthday"])
    assert (noa_birthday.month, noa_birthday.day) == (12, 1)  # in 4 days
    assert all(p["notes"] == sample.NOTE for p, _ in people)
    assert sum(len(gifts) for _, gifts in people) == 4


def test_sample_birthday_never_lands_on_a_leap_day():
    for p, _ in sample.sample_people(date(2028, 2, 25)):  # Noa would be 29 Feb
        assert not p["birthday"].endswith("-02-29")
