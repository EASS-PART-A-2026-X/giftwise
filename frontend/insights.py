"""Numbers and short texts the screens show, worked out from people and gifts.

Pure functions: no Streamlit, no HTTP. A gift counts for a year by when it was last
changed (updated_at), which is when it was marked planned, bought or given.
"""

from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import api

COMMITTED = {"planned", "purchased", "given"}  # money already set aside for a gift
SPENT = {"purchased", "given"}
STATUS_LABEL = {"idea": "Idea", "planned": "Planned", "purchased": "Bought", "given": "Given"}
REACTION_LABEL = {"loved": "❤️ loved it", "liked": "🙂 liked it", "meh": "😐 meh"}


def gift_year(gift: api.Gift) -> int:
    return int(gift["updated_at"][:4])


def spent_in(gifts: list[api.Gift], year: int) -> int:
    """Money spent on bought or given gifts in that year."""
    return sum(g["price"] or 0 for g in gifts if g["status"] in SPENT and gift_year(g) == year)


def committed_in(gifts: list[api.Gift], year: int) -> int:
    """Money planned, spent or given in that year: what counts against a budget."""
    return sum(g["price"] or 0 for g in gifts if g["status"] in COMMITTED and gift_year(g) == year)


def last_given(gifts: list[api.Gift]) -> api.Gift | None:
    given = [g for g in gifts if g["status"] == "given"]
    return max(given, key=lambda g: g["updated_at"]) if given else None


def checklist(login_on: bool, people: list[api.Person], gifts: list[api.Gift]) -> list[tuple]:
    """The 'Get started' steps as (label, done)."""
    return [
        ("Sign in" if login_on else "Open GiftWise", True),
        ("Add someone whose birthday is coming up", any(p["birthday"] for p in people)),
        ("Save a gift idea for them", bool(gifts)),
    ]


def year_summary(gifts: list[api.Gift], year: int) -> dict:
    given = [g for g in gifts if g["status"] == "given" and gift_year(g) == year]
    return {
        "year": year,
        "given": len(given),
        "loved": sum(1 for g in given if g["reaction"] == "loved"),
        "spent": spent_in(gifts, year),
    }


def share_text(person: api.Person, gifts: list[api.Gift]) -> str:
    """A plain-text list of gift ideas to send to family, so nobody buys the same thing."""
    lines = [f"🎁 Gift ideas for {person['name']}"]
    if person["birthday"]:
        lines[0] += f" (birthday {date.fromisoformat(person['birthday']):%d %b})"
    open_ideas = [g for g in gifts if g["status"] in {"idea", "planned"}]
    taken = [g for g in gifts if g["status"] in SPENT]
    for g in open_ideas:
        price = f" (~₪{g['price']})" if g["price"] else ""
        lines.append(f"• {g['title']}{price}")
    if taken:
        lines.append("Already bought: " + ", ".join(g["title"] for g in taken))
    if not open_ideas and not taken:
        lines.append("No ideas yet. Any suggestions?")
    lines.append("Sent from GiftWise")
    return "\n".join(lines)


def whatsapp_url(text: str) -> str:
    return "https://wa.me/?text=" + quote(text)


def shop_url(search: str) -> str:
    """Google Shopping results for an AI idea's search phrase."""
    return "https://www.google.com/search?tbm=shop&q=" + quote(search)


DEFAULT_TIMEZONE = "Asia/Jerusalem"


def today_in(tz: str | None) -> date:
    """Today where the user is (their browser's time zone), not where the server is:
    Streamlit Cloud runs on UTC, which is still "yesterday" after midnight in Israel."""
    try:
        zone = ZoneInfo(tz or DEFAULT_TIMEZONE)
    except (ValueError, ZoneInfoNotFoundError):  # unknown name, or no time zone data
        try:
            zone = ZoneInfo(DEFAULT_TIMEZONE)
        except ZoneInfoNotFoundError:
            zone = timezone(timedelta(hours=2))  # Israel's winter time, as a last resort
    return datetime.now(zone).date()
