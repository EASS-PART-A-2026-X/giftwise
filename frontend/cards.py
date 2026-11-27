"""HTML for the Home dashboard cards. Pure functions: data in, HTML out.

Every piece of user text goes through html.escape, so a name like "<b>Noa</b>" is shown
as text. The look (gw-* classes) lives in style.py.
"""

import html
from datetime import date

import api

STATUS_CHIP = {
    "idea": ("💡", "idea"),
    "planned": ("📝", "planned"),
    "purchased": ("🛍️", "bought"),
    "given": ("🎁", "given"),
}
AVATAR_COLORS = ["#1f7a46", "#c8102e", "#2a5db0", "#b5651d", "#7a3fa0", "#0f7c80"]


def countdown(days: int) -> str:
    return "Today! 🎉" if days == 0 else "1 day" if days == 1 else f"{days} days"


def gift_chips(gifts: list[api.Gift]) -> str:
    chips = "".join(
        f'<span class="gw-chip gw-{g["status"]}">{STATUS_CHIP[g["status"]][0]} '
        f"{STATUS_CHIP[g['status']][1]}: {html.escape(g['title'])}</span>"
        for g in gifts
    )
    return f'<div class="gw-chips">{chips}</div>' if chips else ""


def tiles_html(people: int, birthdays: int, to_buy: int, days: int) -> str:
    tiles = [
        ("gw-t1", "🧑", people, "People"),
        ("gw-t2", "🎂", birthdays, f"Birthdays in {days} days"),
        ("gw-t3", "🛍️", to_buy, "Gifts still to buy"),
    ]
    return (
        '<div class="gw-tiles">'
        + "".join(
            f'<div class="gw-tile {cls}"><div class="gw-ico">{icon}</div>'
            f'<div><div class="gw-n">{n}</div><div class="gw-l">{label}</div></div></div>'
            for cls, icon, n, label in tiles
        )
        + "</div>"
    )


def next_up_html(item: api.Upcoming, gifts: list[api.Gift]) -> str:
    """The big 'next birthday' card, with that person's gift ideas inside it."""
    person = item["person"]
    day = date.fromisoformat(item["next_birthday"]).strftime("%A %d %B")
    flakes = "".join(
        f'<span class="gw-flake" style="left:{x}%;top:{y}%;font-size:{s}px">❄</span>'
        for x, y, s in [
            (4, 8, 16),
            (38, 18, 20),
            (55, 60, 14),
            (68, 12, 26),
            (83, 70, 16),
            (25, 72, 12),
            (93, 30, 12),
        ]
    )
    ideas = (
        gift_chips(gifts)
        or '<div class="gw-chips"><span class="gw-chip">'
        "No gift ideas yet: add one in People</span></div>"
    )
    return (
        f'<div class="gw-hero">{flakes}<div class="gw-hero-top">'
        '<div><div class="gw-k">NEXT BIRTHDAY</div>'
        f'<div class="gw-name">{html.escape(person["name"])}</div>'
        f'<div class="gw-sub">turns {item["turning"]} · {day}</div></div>'
        '<div class="gw-right"><div class="gw-k">IN</div>'
        f'<div class="gw-count">{countdown(item["days_until"])}</div></div></div>'
        f'<div class="gw-hero-ideas">{ideas}</div></div>'
    )


def later_row_html(item: api.Upcoming, gifts: list[api.Gift]) -> str:
    """One row of 'Later this month': avatar, name, date, gifts, countdown pill."""
    person = item["person"]
    name = person["name"]
    color = AVATAR_COLORS[sum(map(ord, name)) % len(AVATAR_COLORS)]
    initial = html.escape(name[:1].upper())
    day = date.fromisoformat(item["next_birthday"]).strftime("%a %d %b")
    ideas = gift_chips(gifts) or '<div class="gw-muted">No gift ideas yet</div>'
    return (
        f'<div class="gw-row"><div class="gw-av" style="background:{color}">{initial}</div>'
        f'<div class="gw-row-main"><div><b>{html.escape(name)}</b> turns {item["turning"]}'
        f" · {day}</div>{ideas}</div>"
        f'<div class="gw-when">in {countdown(item["days_until"])}</div></div>'
    )
