"""Birthday reminders for the user's own calendar (Google, Apple, Outlook): an .ics file.

Each birthday is a yearly all-day event with alerts a week and a day before. The app
cannot send notifications itself, so the calendar the user already has does it.
"""

from datetime import UTC, date, datetime

PRODID = "-//GiftWise//Birthdays//EN"


def _escape(text: str) -> str:
    """iCalendar text rules: backslash, semicolon, comma and newline are escaped."""
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def birthday_event(person_id: int, name: str, birthday: date, stamp: datetime) -> list[str]:
    # 29 February is celebrated on 28 February in other years, like the backend does
    month, day = (
        (2, 28) if (birthday.month, birthday.day) == (2, 29) else (birthday.month, birthday.day)
    )
    start = date(birthday.year, month, day)
    return [
        "BEGIN:VEVENT",
        f"UID:giftwise-person-{person_id}@giftwise",
        f"DTSTAMP:{stamp:%Y%m%dT%H%M%SZ}",
        f"DTSTART;VALUE=DATE:{start:%Y%m%d}",
        "RRULE:FREQ=YEARLY",
        f"SUMMARY:{_escape(f'🎂 {name} birthday')}",
        f"DESCRIPTION:{_escape('Gift ideas: https://giftwise.streamlit.app')}",
        "TRANSP:TRANSPARENT",
        *_alarm("-P7D", f"{name}'s birthday is in a week. Time to pick a gift!"),
        *_alarm("-P1D", f"{name}'s birthday is tomorrow."),
        "END:VEVENT",
    ]


def _alarm(trigger: str, text: str) -> list[str]:
    return [
        "BEGIN:VALARM",
        "ACTION:DISPLAY",
        f"TRIGGER:{trigger}",
        f"DESCRIPTION:{_escape(text)}",
        "END:VALARM",
    ]


def calendar_file(people: list[dict], now: datetime | None = None) -> str:
    """One .ics file with a yearly event for everyone who has a birthday."""
    stamp = (now or datetime.now(UTC)).astimezone(UTC)
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:{PRODID}", "CALSCALE:GREGORIAN"]
    for p in people:
        if p.get("birthday"):
            lines += birthday_event(p["id"], p["name"], date.fromisoformat(p["birthday"]), stamp)
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"
