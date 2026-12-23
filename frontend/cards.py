"""HTML for the cards on every screen. Pure functions: data in, HTML out.

Every piece of user text goes through html.escape, so a name like "<b>Noa</b>" is shown
as text. The look (gw-* classes) lives in style.py.
"""

import calendar
import html
from datetime import date

import api
import insights

STATUS_ICON = {"idea": "💡", "planned": "📝", "purchased": "🛍️", "given": "🎁"}
AVATAR_COLORS = ["#1F3A2B", "#8E2B22", "#5B3B24", "#9A6A16", "#3E6B47", "#6B3A4A"]
UPCOMING_SOON = 30


def esc(text: str) -> str:
    return html.escape(text)


def countdown(days: int) -> str:
    return "Today! 🎉" if days == 0 else "1 day" if days == 1 else f"{days} days"


def money(amount: int) -> str:
    return f"₪{amount:,}"


def avatar(name: str, size: int = 42) -> str:
    color = AVATAR_COLORS[sum(map(ord, name)) % len(AVATAR_COLORS)]
    return (
        f'<div class="gw-av" style="background:{color};width:{size}px;height:{size}px">'
        f"{esc(name[:1].upper())}</div>"
    )


def gift_chip(gift: api.Gift) -> str:
    status = gift["status"]
    return (
        f'<span class="gw-chip gw-{status}">{STATUS_ICON[status]} '
        f"{insights.STATUS_LABEL[status]}: <bdi>{esc(gift['title'])}</bdi></span>"
    )


def gift_chips(gifts: list[api.Gift]) -> str:
    chips = "".join(gift_chip(g) for g in gifts)
    return f'<div class="gw-chips">{chips}</div>' if chips else ""


def tiles_html(people: int, birthdays: int, spent: int, days: int, year: int) -> str:
    tiles = [
        ("gw-t1", "🧑", str(people), "People"),
        ("gw-t2", "🎂", str(birthdays), f"Birthdays in {days} days"),
        ("gw-t3", "💸", money(spent), f"Spent in {year}"),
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


def budget_bar(used: int, budget: int | None, dark: bool = True) -> str:
    if not budget:
        return ""
    pct = min(100, round(100 * used / budget))
    over = " gw-over" if used > budget else ""
    cls = "gw-budget" + ("" if dark else " gw-budget-light") + over
    return (
        f'<div class="{cls}">Budget: {money(used)} of {money(budget)}'
        f'<div class="gw-bbar"><i style="width:{pct}%"></i></div></div>'
    )


def last_given_line(gift: api.Gift | None) -> str:
    if gift is None:
        return ""
    reaction = insights.REACTION_LABEL.get(gift["reaction"] or "", "")
    return (
        f'<div class="gw-last">Last time: {esc(gift["title"])}'
        + (f" · {reaction}" if reaction else "")
        + "</div>"
    )


def next_up_html(item: api.Upcoming, gifts: list[api.Gift], year: int) -> str:
    """The big 'next birthday' card: countdown, budget, gift ideas, and last year's gift."""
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
    open_gifts = [g for g in gifts if g["status"] != "given" or insights.gift_year(g) == year]
    ideas = gift_chips(open_gifts) or (
        '<div class="gw-chips"><span class="gw-chip">No gift ideas yet: add one in People'
        "</span></div>"
    )
    return (
        f'<div class="gw-hero">{flakes}<div class="gw-hero-top">'
        '<div><div class="gw-k">NEXT BIRTHDAY</div>'
        f'<div class="gw-name">{esc(person["name"])}</div>'
        f'<div class="gw-sub">turns {item["turning"]} · {day}</div></div>'
        '<div class="gw-right"><div class="gw-k">IN</div>'
        f'<div class="gw-count">{countdown(item["days_until"])}</div></div></div>'
        + budget_bar(insights.committed_in(gifts, year), person["default_budget"])
        + f'<div class="gw-hero-ideas">{ideas}'
        + last_given_line(insights.last_given([g for g in gifts if insights.gift_year(g) < year]))
        + "</div></div>"
    )


SHOW_IDEAS_UP_TO = 3  # a shared board lists gift ideas for up to 3 people, then names only


def shared_day_html(items: list[api.Upcoming], gifts: dict[int, list[api.Gift]], year: int) -> str:
    """One board for everyone whose birthday is on the same, nearest day."""
    first = items[0]
    day = date.fromisoformat(first["next_birthday"]).strftime("%A %d %B")
    with_ideas = len(items) <= SHOW_IDEAS_UP_TO
    rows = []
    for item in items:
        person = item["person"]
        theirs = gifts.get(person["id"], [])
        open_gifts = [g for g in theirs if g["status"] != "given" or insights.gift_year(g) == year]
        ideas = ""
        if with_ideas:
            ideas = gift_chips(open_gifts) or (
                '<div class="gw-chips"><span class="gw-chip">No gift ideas yet</span></div>'
            )
        rows.append(
            f'<div class="gw-shared-row"><div><b dir="auto">{esc(person["name"])}</b>'
            f' <span class="gw-sub">turns {item["turning"]}</span></div>{ideas}</div>'
        )
    body = "".join(rows)
    if not with_ideas:
        body = f'<div class="gw-shared-names">{body}</div>'
    return (
        '<div class="gw-hero gw-shared"><div class="gw-hero-top">'
        f'<div><div class="gw-k">NEXT BIRTHDAYS</div>'
        f'<div class="gw-name">{len(items)} birthdays</div>'
        f'<div class="gw-sub">{day}</div></div>'
        '<div class="gw-right"><div class="gw-k">IN</div>'
        f'<div class="gw-count">{countdown(first["days_until"])}</div></div></div>'
        f'<div class="gw-hero-ideas">{body}</div></div>'
    )


def later_row_html(item: api.Upcoming, gifts: list[api.Gift]) -> str:
    """One row of 'Later this month': avatar, name, date, gifts, countdown pill."""
    person = item["person"]
    day = date.fromisoformat(item["next_birthday"]).strftime("%a %d %b")
    ideas = gift_chips(gifts) or '<div class="gw-muted">No gift ideas yet</div>'
    return (
        f'<div class="gw-row">{avatar(person["name"])}'
        f'<div class="gw-row-main"><div><b>{esc(person["name"])}</b> turns {item["turning"]}'
        f" · {day}</div>{ideas}</div>"
        f'<div class="gw-when">in {countdown(item["days_until"])}</div></div>'
    )


def person_card_html(person: api.Person, gifts: list[api.Gift], days: int | None, year: int) -> str:
    """One person in the People list: avatar, name, a one-line summary, and when."""
    ideas = [g for g in gifts if g["status"] in {"idea", "planned"}]
    gone = insights.last_given(gifts)
    if ideas:
        summary = f"💡 {len(ideas)} idea{'s' if len(ideas) != 1 else ''}"
    elif gone:
        summary = f"🎁 Gave {esc(gone['title'])}"
        if gone["reaction"] in insights.REACTION_LABEL:
            summary += " · " + insights.REACTION_LABEL[gone["reaction"]].split()[0]
    else:
        summary = "No ideas yet"
    if person["default_budget"]:
        used = insights.committed_in(gifts, year)
        summary += f" · {money(used)}/{money(person['default_budget'])}"
    if days is not None and days <= UPCOMING_SOON:
        pill = f'<div class="gw-when">{countdown(days)}</div>'
    elif person["birthday"]:
        born = date.fromisoformat(person["birthday"])
        pill = f'<div class="gw-when gw-when-later">{born:%b %d}</div>'
    else:
        pill = '<div class="gw-when gw-when-later">No birthday</div>'
    return (
        f'<div class="gw-row gw-person">{avatar(person["name"])}'
        f'<div class="gw-row-main"><div><b>{esc(person["name"])}</b> · '
        f'{esc(person["relationship"])}</div><div class="gw-muted">{summary}</div></div>'
        f"{pill}</div>"
    )


def checklist_html(steps: list[tuple[str, bool]]) -> str:
    done = sum(1 for _, ok in steps if ok)
    rows = "".join(
        f'<div class="gw-step{" gw-done" if ok else ""}"><span class="gw-dot">'
        f"{'✓' if ok else ''}</span><span>{esc(label)}</span></div>"
        for label, ok in steps
    )
    pct = round(100 * done / len(steps))
    return (
        f'<div class="gw-check"><b>Get started · {done} of {len(steps)}</b>'
        f'<div class="gw-pbar"><i style="width:{pct}%"></i></div>{rows}</div>'
    )


def empty_state_html() -> str:
    return (
        '<div class="gw-empty"><div class="gw-empty-icon">🎂</div>'
        "<h3>Who's celebrating next?</h3>"
        "<p>Add one person and GiftWise starts counting down to their birthday.</p></div>"
    )


def calendar_html(people: list[api.Person], today: date, soon: set[int]) -> str:
    """Twelve months from this one, each with its birthdays in day order."""
    by_month: dict[int, list[tuple[int, api.Person]]] = {}
    for p in people:
        if p["birthday"]:
            b = date.fromisoformat(p["birthday"])
            day = 28 if (b.month, b.day) == (2, 29) and not calendar.isleap(today.year) else b.day
            by_month.setdefault(b.month, []).append((day, p))
    months = []
    for i in range(12):
        month = (today.month - 1 + i) % 12 + 1
        year = today.year + (today.month - 1 + i) // 12
        rows = (
            "".join(
                f'<div class="gw-cal-row{" gw-soon" if p["id"] in soon else ""}">'
                f'<span class="gw-cal-day">{day:02d}</span>{esc(p["name"])}</div>'
                for day, p in sorted(by_month.get(month, []), key=lambda t: (t[0], t[1]["name"]))
            )
            or '<div class="gw-muted">—</div>'
        )
        months.append(
            f'<div class="gw-cal-month"><div class="gw-cal-name">{calendar.month_name[month]}'
            f' <span class="gw-muted">{year}</span></div>{rows}</div>'
        )
    return f'<div class="gw-cal">{"".join(months)}</div>'


def year_summary_html(summary: dict) -> str:
    if not summary["given"] and not summary["spent"]:
        return ""
    loved = f", and {summary['loved']} were loved ❤️" if summary["loved"] else ""
    return (
        f'<div class="gw-wrapped"><div class="gw-k">YOUR {summary["year"]} IN GIFTS</div>'
        f'<div class="gw-wrapped-big">{summary["given"]} gift'
        f"{'s' if summary['given'] != 1 else ''} given{loved}</div>"
        f'<div class="gw-sub">{money(summary["spent"])} spent on the people you love</div></div>'
    )


def ideas_intro_html() -> str:
    return (
        '<div class="gw-soon-card"><div class="gw-empty-icon">✨</div>'
        "<h3>Gift ideas by AI</h3>"
        "<p>Pick a person. GiftWise suggests gifts from their interests, your budget and how "
        "they liked past gifts. Save the ones you like to their list.</p></div>"
    )


def idea_card_html(idea: api.GiftIdea) -> str:
    return (
        # A card class of its own: "gw-idea" is the status class of an idea gift chip.
        '<div class="gw-ai-idea"><div class="gw-ai-idea-top">'
        f'<b dir="auto">{esc(idea["title"])}</b>'
        f'<span class="gw-ai-idea-price">~₪{idea["price"]:,}</span></div>'
        f'<p dir="auto">{esc(idea["why"])}</p></div>'
    )


def person_facts_html(person: api.Person, gifts: list[api.Gift], year: int) -> str:
    """What to remember while choosing a gift: interests, dislikes, budget, last gift."""

    def tags(values: list[str], cls: str) -> str:
        return "".join(f'<span class="gw-tag {cls}">{esc(v)}</span>' for v in values)

    parts = []
    if person["interests"]:
        parts.append(f"<div><b>Likes</b> {tags(person['interests'], 'gw-like')}</div>")
    if person["dislikes"]:
        parts.append(f"<div><b>Avoid</b> {tags(person['dislikes'], 'gw-avoid')}</div>")
    bar = budget_bar(insights.committed_in(gifts, year), person["default_budget"], dark=False)
    if bar:
        parts.append(bar)
    last = insights.last_given(gifts)
    if last:
        parts.append(last_given_line(last))
    if not parts:
        return ""
    return f'<div class="gw-facts">{"".join(parts)}</div>'


def tab_html(label: str) -> str:
    """The label in a panel's top-left corner, with a double rule running to the right."""
    return (
        f'<div class="gw-tabrow"><span class="gw-tab"><span>{esc(label)}</span></span>'
        '<i class="gw-tabline"></i></div>'
    )
