"""GiftWise in the browser: a dashboard, people and their gifts.

Every backend call goes through api.py; this file never touches HTTP or the database.
"""

import string
from datetime import date

import streamlit as st

import analytics
import api
import auth
import background
import cards
import intro
import style

st.set_page_config(page_title="GiftWise", page_icon="🎁", layout="centered")

RELATIONS = ["family", "partner", "friend", "colleague", "other"]
OCCASIONS = ["birthday", "anniversary", "holiday", "wedding", "other"]
STATUSES = ["idea", "planned", "purchased", "given"]
REACTIONS = [None, "loved", "liked", "meh"]
TO_BUY = {"idea", "planned"}
UPCOMING_DAYS = 30

# A coloured badge per gift status (Streamlit's :color-badge[...] Markdown).
STATUS_BADGE = {
    "idea": ":gray-badge[💡 idea]",
    "planned": ":orange-badge[📝 planned]",
    "purchased": ":green-badge[🛍️ purchased]",
    "given": ":violet-badge[🎁 given]",
}

# Every ASCII punctuation mark, prefixed with a backslash.
MARKDOWN_ESCAPES = str.maketrans({c: "\\" + c for c in string.punctuation})


def plain(text: str) -> str:
    """Escape Markdown so user text is shown, not interpreted."""
    return text.translate(MARKDOWN_ESCAPES)


def gift_line(gift: api.Gift) -> str:
    """One gift as Markdown: its status badge, then its title."""
    return f"{STATUS_BADGE[gift['status']]} {plain(gift['title'])}"


def track(event: str, **properties) -> None:
    """Record a product event for this visit (no personal data). See analytics.py."""
    visitor = st.session_state.setdefault("visitor", analytics.new_visitor_id())
    analytics.track(visitor, event, properties)


def show_error(exc: api.BackendError) -> None:
    st.error(str(exc))
    track("error_shown", kind=type(exc).__name__, status=exc.status)


def notify(message: str) -> None:
    """Remember a success message, then rerun so every list shows fresh data."""
    st.session_state["notice"] = message
    st.rerun()


def tags(text: str) -> list[str]:
    """'yoga, coffee , ' -> ['yoga', 'coffee']"""
    return [part.strip() for part in text.split(",") if part.strip()]


def when(days: int) -> str:
    return {0: "today 🎉", 1: "tomorrow"}.get(days, f"in {days} days")


def person_fields(key: str, person: api.Person | None = None) -> dict:
    """Draw the person inputs (inside a form) and return them as a request body."""
    p: dict = dict(person) if person else {}
    born = date.fromisoformat(p["birthday"]) if p.get("birthday") else None
    name = st.text_input("Name", p.get("name", ""), max_chars=100, required=True, key=f"{key}-name")
    left, right = st.columns(2)
    relationship = left.selectbox(
        "Relationship",
        RELATIONS,
        index=RELATIONS.index(p.get("relationship", "friend")),
        key=f"{key}-relationship",
    )
    birthday = right.date_input(
        "Birthday",
        value=born,
        min_value=date(1900, 1, 1),
        max_value=date.today(),
        format="DD/MM/YYYY",
        help="For an older year, type the date, e.g. 05/12/1998.",
        key=f"{key}-birthday",
    )
    interests = st.text_input(
        "Interests, comma-separated",
        ", ".join(p.get("interests", [])),
        placeholder="yoga, coffee, board games",
        key=f"{key}-interests",
    )
    dislikes = st.text_input(
        "Dislikes, comma-separated",
        ", ".join(p.get("dislikes", [])),
        placeholder="candles, kitchen gadgets",
        key=f"{key}-dislikes",
    )
    budget = st.number_input(
        "Usual budget (₪)",
        min_value=0,
        max_value=100_000,
        value=p.get("default_budget"),
        step=50,
        placeholder="No budget set",
        key=f"{key}-budget",
    )
    notes = st.text_area("Notes", p.get("notes") or "", max_chars=2000, key=f"{key}-notes")
    return {
        "name": name,
        "relationship": relationship,
        "birthday": birthday.isoformat() if birthday else None,
        "interests": tags(interests),
        "dislikes": tags(dislikes),
        "default_budget": budget,
        "notes": notes.strip() or None,
    }


def gift_fields(key: str, gift: api.Gift | None = None) -> dict:
    """Draw the gift inputs (inside a form) and return them as a request body."""
    g: dict = dict(gift) if gift else {}
    title = st.text_input(
        "Gift", g.get("title", ""), max_chars=120, required=True, key=f"{key}-title"
    )
    price_col, status_col, reaction_col = st.columns(3)
    price = price_col.number_input(
        "Price (₪)",
        min_value=0,
        max_value=100_000,
        value=g.get("price"),
        step=10,
        placeholder="Unknown",
        key=f"{key}-price",
    )
    status = status_col.selectbox(
        "Status",
        STATUSES,
        index=STATUSES.index(g.get("status", "idea")),
        key=f"{key}-status",
    )
    reaction = reaction_col.selectbox(
        "Reaction",
        REACTIONS,
        index=REACTIONS.index(g.get("reaction")),
        format_func=lambda r: "—" if r is None else r,
        help="Only for a gift that was given.",
        key=f"{key}-reaction",
    )
    return {
        "title": title,
        "price": price,
        "status": status,
        "reaction": reaction if status == "given" else None,
    }


# ---------- intro: once per visit ----------

background.show_background()
style.show_style()

if not st.session_state.get("opened"):
    st.session_state["opened"] = True
    track("app_opened")

user = auth.current_user()

# The opening video plays once. After it, the address carries ?intro=seen, so a refresh
# (a new Streamlit session) goes straight on. A signed-in user never sees it again.
signed_in = auth.login_enabled() and user is not None
if (
    not signed_in
    and not st.session_state.get("intro_seen")
    and st.query_params.get("intro") != "seen"
):
    st.session_state["intro_seen"] = True
    st.query_params["intro"] = "seen"
    intro.show_intro()

# ---------- who is this? ----------

if user is None:  # sign-in is on and nobody is signed in yet
    st.html(
        '<div style="text-align:center;padding:8px 0 4px">'
        '<div style="font:700 46px/1.1 Georgia,serif">'
        '<span style="color:#c8102e">Gift</span><span style="color:#d4a017">Wise</span> 🎄</div>'
        f'<div style="color:#5b6b60;margin:6px 0 22px">{intro.SLOGAN}</div>'
        '<div style="font-size:17px;color:#1f2a24">Sign in to keep your own list of people, '
        "birthdays and gift ideas.</div>"
        '<div style="font-size:13px;color:#8a958e;margin-top:6px">'
        "Only you can see your list.</div></div>"
    )
    st.button(
        "Sign in with Google", key="sign-in", type="primary", width="stretch", on_click=auth.sign_in
    )
    if not st.session_state.get("sign_in_shown"):
        st.session_state["sign_in_shown"] = True
        track("sign_in_shown")
    st.stop()

uid = user["id"]  # passed to every backend call; the backend returns only this user's data
if auth.login_enabled() and not st.session_state.get("signed_in_tracked"):
    st.session_state["signed_in_tracked"] = True
    track("signed_in")

# ---------- load everything the page shows ----------

if notice := st.session_state.pop("notice", None):
    st.success(notice)

try:
    with st.spinner("Loading your people and gifts..."):
        people = api.list_people(uid)
        upcoming = api.upcoming_birthdays(uid, UPCOMING_DAYS)
        gifts = {p["id"]: api.list_gifts(uid, p["id"]) for p in people}
except api.BackendError as exc:
    show_error(exc)
    st.stop()  # nothing else on this page works without the backend

st.html(
    '<div style="text-align:center;margin:0 0 4px">'
    '<div style="font:700 46px/1.1 Georgia,serif;letter-spacing:.5px">'
    '<span style="color:#c8102e">Gift</span><span style="color:#d4a017">Wise</span> 🎄</div>'
    f'<div style="color:#5b6b60;margin-top:4px">{intro.SLOGAN}</div></div>'
)

if auth.login_enabled():
    hello, out = st.columns([4, 1], vertical_alignment="center")
    hello.caption(f"Signed in as {plain(user['name'])}")
    out.button("Sign out", key="sign-out", width="stretch", on_click=auth.sign_out)

home, people_tab, add = st.tabs(["Home", "People", "Add a person"], key="tab")

# ---------- Home: the dashboard ----------

with home:
    to_buy = sum(1 for gs in gifts.values() for g in gs if g["status"] in TO_BUY)
    st.html(cards.tiles_html(len(people), len(upcoming), to_buy, UPCOMING_DAYS))

    if not people:
        st.info("No people yet. Add the first one in the 'Add a person' tab.")
    elif not upcoming:
        st.info(
            f"No birthdays in the next {UPCOMING_DAYS} days. "
            "Add birthdays to people in the 'People' tab."
        )
    else:
        first, *later = upcoming
        st.html(cards.next_up_html(first, gifts.get(first["person"]["id"], [])))
        if later:
            st.subheader("Later this month")
            st.html(
                "".join(cards.later_row_html(i, gifts.get(i["person"]["id"], [])) for i in later)
            )

# ---------- People: edit, delete, and each person's gifts ----------

with people_tab:
    if not people:
        st.info("No people yet. Add the first one in the 'Add a person' tab.")
    for person in people:
        pid = person["id"]
        name = plain(person["name"])
        birthday = person["birthday"]
        label = f"{name} · {person['relationship']}" + (
            f" · 🎂 {date.fromisoformat(birthday):%d %b}" if birthday else ""
        )
        with st.expander(label):
            with st.form(f"edit-{pid}"):
                changes = person_fields(f"edit-{pid}", person)
                save_col, delete_col = st.columns(2)
                save = save_col.form_submit_button(
                    "Save changes", key=f"save-{pid}", width="stretch", type="primary"
                )
                delete = delete_col.form_submit_button(
                    "Delete person", key=f"delete-{pid}", width="stretch"
                )
                if save and not changes["name"].strip():
                    st.warning("Give the person a name before saving.")
                else:
                    try:
                        if save:
                            api.update_person(uid, pid, changes)
                            track("person_updated", has_birthday=bool(changes["birthday"]))
                            notify(f"Saved {plain(changes['name'])}.")
                        if delete:
                            api.delete_person(uid, pid)
                            track("person_deleted", gifts=len(gifts.get(pid, [])))
                            notify(f"Deleted {name} and their gifts.")
                    except api.BackendError as exc:
                        show_error(exc)

            st.markdown("**Gifts**")
            their_gifts = gifts.get(pid, [])
            if not their_gifts:
                st.caption("No gifts yet. Add the first idea below.")
            for gift in their_gifts:
                gid = gift["id"]
                with st.form(f"gift-{gid}"):
                    st.markdown(gift_line(gift))
                    gift_changes = gift_fields(f"gift-{gid}", gift)
                    g_save, g_delete = st.columns(2)
                    save_gift = g_save.form_submit_button(
                        "Save gift",
                        key=f"save-gift-{gid}",
                        width="stretch",
                        type="primary",
                    )
                    delete_gift = g_delete.form_submit_button(
                        "Delete gift", key=f"delete-gift-{gid}", width="stretch"
                    )
                    try:
                        if save_gift:
                            api.update_gift(uid, gid, gift_changes)
                            track(
                                "gift_updated",
                                status_from=gift["status"],
                                status_to=gift_changes["status"],
                                reaction=gift_changes["reaction"],
                            )
                            notify(f"Saved {plain(gift_changes['title'])}.")
                        if delete_gift:
                            api.delete_gift(uid, gid)
                            track("gift_deleted", status=gift["status"])
                            notify(f"Deleted {plain(gift['title'])}.")
                    except api.BackendError as exc:
                        show_error(exc)

            with st.form(f"add-gift-{pid}", clear_on_submit=True):
                st.caption("Add a gift idea")
                new_gift = gift_fields(f"add-gift-{pid}")
                submitted = st.form_submit_button(
                    "Add gift",
                    key=f"add-gift-submit-{pid}",
                    width="stretch",
                    type="primary",
                )
                if submitted and not new_gift["title"].strip():
                    st.warning("Give the gift a name before saving.")
                elif submitted:
                    try:
                        created = api.create_gift(uid, pid, new_gift)
                    except api.BackendError as exc:
                        show_error(exc)
                    else:
                        track(
                            "gift_added", status=created["status"], has_price=bool(created["price"])
                        )
                        notify(f"Added {plain(created['title'])} for {name}.")

# ---------- Add a person ----------

with add, st.form("add", clear_on_submit=True):
    new_person = person_fields("add")
    submitted = st.form_submit_button(
        "Add person", key="add-submit", width="stretch", type="primary"
    )
    if submitted and not new_person["name"].strip():
        st.warning("Give the person a name before saving.")
    elif submitted:
        try:
            created = api.create_person(uid, new_person)
        except api.BackendError as exc:
            show_error(exc)
        else:
            track(
                "person_added",
                relationship=created["relationship"],
                has_birthday=bool(created["birthday"]),
                interests=len(created["interests"]),
            )
            notify(f"Added {plain(created['name'])}.")
