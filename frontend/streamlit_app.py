"""GiftWise in the browser: a dashboard, people and their gifts, a calendar.

Every backend call goes through api.py; this file never touches HTTP or the database.
Pages: Home, People (a list, then one person's page), Calendar, Ideas (AI gift ideas),
and Add a person. Reversible changes offer Undo; plain successes show a short toast.
"""

import string
from datetime import date, datetime

import streamlit as st

import analytics
import api
import auth
import background
import calendar_ics
import cards
import insights
import intro
import privacy
import sample
import style

st.set_page_config(page_title="GiftWise", page_icon="🎁", layout="centered")

RELATIONS = ["family", "partner", "friend", "colleague", "other"]
STATUSES = ["idea", "planned", "purchased", "given"]
REACTIONS = [None, "loved", "liked", "meh"]
UPCOMING_DAYS = 30
LANDING_URL = "https://giftwise-uy37.onrender.com"  # the landing page (landing/ in this repo)
GUIDE_URL = f"{LANDING_URL}/perfect-gift.html"  # how to choose the perfect gift, and when
# ?from=app tells the landing page that this visitor is signed in, so its buttons say
# "Back to my list" instead of "Check in". The sign-in screen sends ?from=signin instead.
LANDING_FROM_APP = f"{LANDING_URL}/?from=app"
GUIDE_FROM_APP = f"{GUIDE_URL}?from=app"
LANDING_FROM_SIGN_IN = f"{LANDING_URL}/?from=signin"
NOTIFY_URL = f"{LANDING_URL}/notify.html"
CODE_MINUTES = 14  # the backend's codes last 15; show a new one a little before that
PAGES = {
    "home": "Home",
    "people": "People",
    "calendar": "Calendar",
    "ideas": "Ideas",
    "add": "Add a person",
}
PERSON_FIELDS = [
    "name",
    "relationship",
    "birthday",
    "interests",
    "dislikes",
    "default_budget",
    "notes",
]
GIFT_FIELDS = [
    "title",
    "description",
    "occasion",
    "occasion_date",
    "price",
    "status",
    "source",
    "url",
    "reaction",
]

# Every ASCII punctuation mark, prefixed with a backslash.
MARKDOWN_ESCAPES = str.maketrans({c: "\\" + c for c in string.punctuation})


def plain(text: str) -> str:
    """Escape Markdown so user text is shown, not interpreted."""
    return text.translate(MARKDOWN_ESCAPES)


def track(event: str, **properties) -> None:
    """Record a product event for this visit (no personal data). See analytics.py."""
    visitor = st.session_state.setdefault("visitor", analytics.new_visitor_id())
    analytics.track(visitor, event, properties)


SLOW_MS = 1000  # loads slower than this are always reported, to find what is slow


def user_today() -> date:
    """Today in the user's own time zone (from their browser), not the server's UTC."""
    return insights.today_in(st.context.timezone)


def elapsed_ms(since: datetime) -> int:
    return round((datetime.now() - since).total_seconds() * 1000)


def show_error(exc: api.BackendError) -> None:
    st.error(str(exc))
    track("error_shown", kind=type(exc).__name__, status=exc.status)


# ---------- day or night, and labelled panels ----------

THEMES = ("light", "dark")


def set_theme(theme: str) -> None:
    """Remember day or night for this visit, and in the address so a reload keeps it."""
    st.session_state["theme"] = theme
    st.query_params["theme"] = theme


def theme_switch() -> None:
    with st.container(key="theme"):
        day, night = st.columns(2)
        current = st.session_state["theme"]
        day.button(
            "☀",
            key="theme-light",
            help="Day",
            width="stretch",
            type="primary" if current == "light" else "secondary",
            on_click=set_theme,
            args=("light",),
        )
        night.button(
            "☾",
            key="theme-dark",
            help="Night",
            width="stretch",
            type="primary" if current == "dark" else "secondary",
            on_click=set_theme,
            args=("dark",),
        )


def panel(label: str, key: str):
    """A bordered panel with a label tab in its corner (style.py draws both)."""
    box = st.container(key=f"panel-{key}")
    box.html(cards.tab_html(label))
    return box


# ---------- moving between pages ----------


def go(page: str, person: int | None = None) -> None:
    """Switch page on the next run (safe from anywhere, also after the nav is drawn)."""
    st.session_state["goto"] = page
    st.session_state["open_person"] = person
    if st.session_state.get("feedback_seen"):  # an Undo offer belongs to the page it came from
        st.session_state.pop("feedback", None)


def open_ideas(person: int) -> None:
    """The Ideas page, with this person already chosen."""
    go("ideas")
    st.session_state["ideas_for"] = person


def keep_a_page_selected() -> None:
    """Clicking the selected page again would leave none selected: stay where we are."""
    if st.session_state.get("page") is None:
        st.session_state["page"] = st.session_state.get("page_before", "home")
    st.session_state["page_before"] = st.session_state["page"]
    st.session_state["open_person"] = None
    st.session_state.pop("feedback", None)  # an Undo offer belongs to the page it came from


# ---------- feedback after a change ----------


def done(
    message: str,
    undo: tuple | None = None,
    celebrate: bool = False,
    open_person: tuple[int, str] | None = None,
) -> None:
    """Show what happened on the next run, then rerun. The message card offers Undo if the
    change can be reversed, or a way to open the person it was about."""
    st.session_state["feedback"] = {"message": message, "undo": undo, "open": open_person}
    st.session_state["feedback_seen"] = False
    if celebrate:
        st.session_state["celebrate"] = True
    st.rerun()


def run_undo(uid: str, undo: tuple) -> None:
    """Put things back as they were before the last change."""
    kind, data = undo
    if kind == "update_gift":
        api.update_gift(uid, data["id"], data["before"])
    elif kind == "delete_gift":
        api.create_gift(uid, data["person_id"], data["gift"])
    elif kind == "update_person":
        api.update_person(uid, data["id"], data["before"])
    elif kind == "delete_person":
        created = api.create_person(uid, data["person"])
        for gift in data["gifts"]:
            api.create_gift(uid, created["id"], gift)
    elif kind == "delete_ids":  # undo sample data
        for pid in data:
            api.delete_person(uid, pid)
    track("undone", kind=kind)


def body_of(record: dict, fields: list[str]) -> dict:
    return {f: record.get(f) for f in fields if f in record}


# ---------- small helpers for the forms ----------


def tags(text: str) -> list[str]:
    """'yoga, coffee , ' -> ['yoga', 'coffee']"""
    return [part.strip() for part in text.split(",") if part.strip()]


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
        max_value=user_today(),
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
        format_func=lambda s: f"{cards.STATUS_ICON[s]} {insights.STATUS_LABEL[s]}",
        key=f"{key}-status",
    )
    reaction = reaction_col.selectbox(
        "Their reaction",
        REACTIONS,
        index=REACTIONS.index(g.get("reaction")),
        format_func=lambda r: "—" if r is None else insights.REACTION_LABEL[r],
        help="Only for a gift you already gave.",
        key=f"{key}-reaction",
    )
    return {
        "title": title,
        "price": price,
        "status": status,
        "reaction": reaction if status == "given" else None,
    }


def landing_link() -> None:
    """A small "back to the landing page" button at the top of every screen."""
    with st.container(key="home-link"):
        st.link_button(
            "← GiftWise home", LANDING_FROM_APP, help="What GiftWise is and how it works"
        )


def add_sample_data(uid: str) -> None:
    created = []
    for person, gifts in sample.sample_people(user_today()):
        new = api.create_person(uid, person)
        created.append(new["id"])
        for gift in gifts:
            api.create_gift(uid, new["id"], gift)
    track("sample_data_added")
    done("Added 3 sample people. Have a look around!", undo=("delete_ids", created))


def delete_my_data(uid: str) -> None:
    try:
        deleted = api.delete_my_data(uid)
    except api.BackendError as exc:
        show_error(exc)
        return
    track("data_deleted", people=deleted)
    st.session_state.pop("feedback", None)  # nothing left to undo
    st.session_state.pop("confirm_delete", None)
    if auth.login_enabled():
        st.session_state["data_deleted"] = True
        auth.sign_out()  # back to the sign-in screen
    else:
        go("home")
        done(f"Deleted all your data ({deleted} people).")


# Fragments: a click inside one reruns only that card, not the whole page (no new
# background, CSS or data). A change that the rest of the page shows (a saved gift,
# phones turned off) still reruns everything, through done().


@st.fragment
def phone_notifications(uid: str) -> None:
    """Calendar card: link a phone to Sunday / 1st-of-month / day-before notifications."""
    with st.container(key="notify-card"):
        st.html(cards.tab_html("🔔 Phone notifications"))
        try:
            devices = api.notification_devices(uid)
        except api.BackendError:
            st.caption("Couldn't check phone notifications right now.")
            return
        when = "every Sunday, on the 1st of the month and the day before each birthday"
        if devices:
            phones = "1 phone" if devices == 1 else f"{devices} phones"
            st.caption(f"On for {phones}: {when}.")
        else:
            st.caption(f"Get a notification on your phone {when}.")

        now = datetime.now().timestamp()
        code, made = st.session_state.get("notify_code", (None, 0.0))
        if code and now - made > CODE_MINUTES * 60:
            code = None
        if code:
            st.link_button(
                "Open on this phone", f"{NOTIFY_URL}?code={code}", type="primary", width="stretch"
            )
            st.markdown(
                f"Your code: **`{code}`** (good for 15 minutes).  \n"
                f"On a computer? Open `{NOTIFY_URL.removeprefix('https://')}` on your phone "
                "and type the code. On iPhone, the page shows how to add GiftWise to the Home "
                "Screen first."
            )
        elif st.button(
            "Add another phone" if devices else "Turn on for my phone",
            key="notify-on",
            type="secondary" if devices else "primary",
            width="stretch",
        ):
            try:
                st.session_state["notify_code"] = (api.notification_code(uid), now)
            except api.BackendError as exc:
                show_error(exc)
            else:
                track("notifications_code")
                st.rerun()  # the whole page: safe whether this ran as a fragment or not
        if devices and st.button("Turn off on all my phones", key="notify-off", width="stretch"):
            try:
                api.notifications_off(uid)
            except api.BackendError as exc:
                show_error(exc)
            else:
                st.session_state.pop("notify_code", None)
                track("notifications_off")
                done("Phone notifications are off.")


@st.fragment
def ideas_panel(uid: str, people: list[api.Person], days_until: dict[int, int]) -> None:
    """Ideas: choose a person, ask for AI ideas, save one. Asking reruns only this part."""
    order = sorted(people, key=lambda p: (days_until.get(p["id"], 999), p["name"]))
    names = {p["id"]: p["name"] for p in order}
    ids = list(names)
    wanted = st.session_state.get("ideas_for")
    pid = st.selectbox(
        "Gift ideas for",
        ids,
        index=ids.index(wanted) if wanted in ids else 0,
        format_func=names.get,
    )
    st.session_state["ideas_for"] = pid
    person = next(p for p in people if p["id"] == pid)
    name = plain(person["name"])
    if not person["interests"]:
        st.caption(f"Tip: add {name}'s interests and dislikes on their page for better ideas.")
    if st.button(f"✨ Suggest gifts for {name}", key="suggest", type="primary", width="stretch"):
        asked = datetime.now()
        try:
            with st.spinner(f"Thinking of gifts for {name}..."):
                ideas = api.suggest_gifts(uid, pid)
        except api.BackendError as exc:
            show_error(exc)
        else:
            st.session_state["ideas"] = {"person": pid, "ideas": ideas, "saved": []}
            track("ai_ideas_shown", count=len(ideas), ms=elapsed_ms(asked))
    shown = st.session_state.get("ideas")
    if shown and shown["person"] == pid:
        for n, idea in enumerate(shown["ideas"]):
            with st.container(key=f"idea-{n}"):
                st.html(cards.idea_card_html(idea))
                save_col, find_col = st.columns(2)
                if n in shown["saved"]:
                    save_col.button("✓ Saved", key=f"saved-idea-{n}", disabled=True)
                elif save_col.button("Save to their list", key=f"save-idea-{n}", width="stretch"):
                    gift = {
                        "title": idea["title"],
                        "description": idea["why"],
                        "price": idea["price"],
                        "status": "idea",
                        "source": "ai",
                    }
                    try:
                        api.create_gift(uid, pid, gift)
                    except api.BackendError as exc:
                        show_error(exc)
                    else:
                        shown["saved"].append(n)
                        track("ai_idea_saved")
                        done(f'Saved "{idea["title"]}" to {name}\'s ideas.')
                find_col.link_button(
                    "🔎 Find it", insights.shop_url(idea["search"]), width="stretch"
                )
        st.caption(
            "Ideas by AI: check prices and details before buying. GiftWise sends the AI "
            "only the relationship, age, interests, dislikes, budget and past gift titles, "
            "never names."
        )


# ---------- intro: once per visit ----------

background.show_background()
style.show_style()

# The privacy policy has its own address, open to everyone (Google sign-in links to it).
if st.query_params.get("page") == "privacy":
    st.markdown(privacy.POLICY)
    st.link_button("← Back to GiftWise", "/?embed=true&intro=seen")
    st.stop()

if not st.session_state.get("opened"):
    st.session_state["opened"] = True
    track("app_opened")

user = auth.current_user()

# ---------- who is this? ----------

if user is None:  # sign-in is on and nobody is signed in yet
    if st.session_state.pop("data_deleted", False):
        st.success("Your data was deleted and you are signed out.")
    # Two halves, like a modern sign-in page: the form on the left, a picture on the right.
    st.html(style.WIDE_PAGE)
    form, picture = st.columns([1, 1.05], gap="large", vertical_alignment="center")
    with form:
        with st.container(key="home-link"):
            st.link_button("← Back to the story", LANDING_FROM_SIGN_IN, help="What GiftWise is")
        st.html(style.sign_in_html(intro.SLOGAN))
        st.button(
            "Sign in with Google",
            key="sign-in",
            type="primary",
            width="stretch",
            on_click=auth.sign_in,
        )
        st.html(style.sign_in_notes_html(LANDING_FROM_SIGN_IN))
    with picture:
        st.html(style.SIGN_IN_PICTURE)
    if not st.session_state.get("sign_in_shown"):
        st.session_state["sign_in_shown"] = True
        track("sign_in_shown")
    st.stop()

uid = user["id"]  # passed to every backend call; the backend returns only this user's data
if "theme" not in st.session_state:
    wanted_theme = st.query_params.get("theme", "light")
    st.session_state["theme"] = wanted_theme if wanted_theme in THEMES else "light"
if st.session_state["theme"] == "dark":
    style.show_dark()
if auth.login_enabled() and not st.session_state.get("signed_in_tracked"):
    st.session_state["signed_in_tracked"] = True
    track("signed_in")
if user.get("email") and not st.session_state.get("profile_saved"):
    # once per visit: the backend's users table shows who each user is
    try:
        api.save_profile(uid, user["email"], user.get("full_name"))
        st.session_state["profile_saved"] = True
    except Exception:  # noqa: BLE001  never worth stopping the page; tried again next visit
        pass

# ---------- feedback from the last change ----------

if st.session_state.pop("celebrate", False):
    st.balloons()

feedback = st.session_state.get("feedback")
if feedback:
    st.session_state["feedback_seen"] = True
if feedback and (feedback["undo"] or feedback.get("open")):
    with st.container(key="undo-bar"):
        msg, undo_col, close_col = st.columns([6, 2, 1], vertical_alignment="center")
        msg.markdown(f"✓ {plain(feedback['message'])}")
        if feedback.get("open") and not feedback["undo"]:
            open_id, open_name = feedback["open"]
            if undo_col.button(f"Open {open_name} ›", key="feedback-open"):
                st.session_state.pop("feedback")
                go("people", open_id)
                st.rerun()
        elif undo_col.button("Undo", key="undo", width="stretch"):
            st.session_state.pop("feedback")
            try:
                run_undo(uid, feedback["undo"])
            except api.BackendError as exc:
                show_error(exc)
            else:
                done("Undone.")
        if close_col.button("✕", key="undo-close", help="Dismiss"):
            st.session_state.pop("feedback")
            st.rerun()
elif feedback:
    st.toast(feedback["message"], icon="✅")
    st.session_state.pop("feedback")

# ---------- load everything the page shows ----------


def load_home() -> api.Home:
    """One round trip for the whole page; "today" is the user's day (their time zone).
    If the server does not answer in 10 s it is probably asleep (free hosting sleeps when
    nobody visits): wait for it once, up to a minute, instead of showing an error."""
    try:
        with st.spinner("Loading your people and gifts..."):
            return api.load_home(uid, UPCOMING_DAYS, st.context.timezone)
    except api.BackendNoAnswer, api.BackendUnavailable:
        with st.spinner("Waking up the server. This can take up to a minute..."):
            home = api.load_home(uid, UPCOMING_DAYS, st.context.timezone, api.WAKE_TIMEOUT)
        track("server_woken")
        return home


load_started = datetime.now()
try:
    home = load_home()
except api.BackendError as exc:
    show_error(exc)
    st.stop()  # nothing else on this page works without the backend
people, upcoming = home["people"], home["upcoming"]
gifts: dict[int, list[api.Gift]] = {p["id"]: [] for p in people}
for gift in home["gifts"]:  # newest first, like each person's page
    gifts.setdefault(gift["person_id"], []).append(gift)
load_ms = elapsed_ms(load_started)
if not st.session_state.get("load_timed") or load_ms > SLOW_MS:
    # the first load of a visit (often a cold server) and every slow one; no personal data
    st.session_state["load_timed"] = True
    track("data_loaded", ms=load_ms, people=len(people), slow=load_ms > SLOW_MS)

today = user_today()
all_gifts = [g for gs in gifts.values() for g in gs]
days_until = {item["person"]["id"]: item["days_until"] for item in upcoming}

# "Try it in 10 seconds" on the landing page opens the app with ?sample=1: fill an empty
# list with the sample people once (Undo removes them). A list that has people stays as it is.
if st.query_params.get("sample") == "1":
    del st.query_params["sample"]
    if not people:
        try:
            add_sample_data(uid)
        except api.BackendError as exc:
            show_error(exc)

landing_link()
st.html(
    f'<div class="gw-header">{style.LIGHTS}{style.TITLE}'
    f'<div class="gw-slogan">{intro.SLOGAN}</div></div>'
)

hello, switch, out = st.columns([3.6, 1.2, 1.2], vertical_alignment="center")
if auth.login_enabled():
    hello.caption(f"Signed in as {plain(user['name'])}")
    out.button("Sign out", key="sign-out", width="stretch", on_click=auth.sign_out)
with out if not auth.login_enabled() else switch:  # rightmost when there is no Sign out
    theme_switch()

# Navigation: a row of icons on a computer, a bar at the bottom on a phone (style.py).
if "goto" in st.session_state:
    st.session_state["page"] = st.session_state.pop("goto")
st.session_state.setdefault("page", "home")
page = (
    st.segmented_control(
        "Page",
        list(PAGES),
        format_func=PAGES.get,
        key="page",
        on_change=keep_a_page_selected,
        label_visibility="collapsed",
    )
    or "home"
)
# "Add a person" is the round + at the left of the tab bar (style.py).

# ---------- Home ----------

if page == "home":
    steps = insights.checklist(auth.login_enabled(), people, all_gifts)
    if not all(ok for _, ok in steps):
        st.html(cards.checklist_html(steps))

    if not people:
        st.html(cards.empty_state_html())
        st.button(
            "+ Add your first person",
            key="add-first",
            type="primary",
            width="stretch",
            on_click=go,
            args=("add",),
        )
        if st.button(
            "or try it with sample people", key="sample", type="tertiary", width="stretch"
        ):
            try:
                add_sample_data(uid)
            except api.BackendError as exc:
                show_error(exc)
    else:
        spent = insights.spent_in(all_gifts, today.year)
        st.html(cards.tiles_html(len(people), len(upcoming), spent, UPCOMING_DAYS, today.year))
        if not upcoming:
            st.info(
                f"No birthdays in the next {UPCOMING_DAYS} days. The Calendar shows the whole year."
            )
        else:
            # everyone on the nearest day shares the board; the rest are "later"
            first_day = upcoming[0]["days_until"]
            same_day = [i for i in upcoming if i["days_until"] == first_day]
            later = [i for i in upcoming if i["days_until"] != first_day]
            if len(same_day) == 1:
                first = same_day[0]
                first_id = first["person"]["id"]
                st.html(cards.next_up_html(first, gifts.get(first_id, []), today.year))
            else:
                st.html(cards.shared_day_html(same_day, gifts, today.year))
            cal_col, open_col = st.columns(2)
            cal_col.download_button(
                "📅 Add to my calendar",
                calendar_ics.calendar_file([i["person"] for i in same_day]),
                file_name=(
                    f"{same_day[0]['person']['name']}-birthday.ics"
                    if len(same_day) == 1
                    else f"birthdays-{same_day[0]['next_birthday']}.ics"
                ),
                mime="text/calendar",
                key="ics-next",
                width="stretch",
                on_click="ignore",
            )
            if len(same_day) == 1:
                open_col.button(
                    f"Open {first['person']['name']} ›",
                    key="open-next",
                    width="stretch",
                    on_click=go,
                    args=("people", first_id),
                )
            else:
                open_col.button(
                    "See them in People ›",
                    key="open-next",
                    width="stretch",
                    on_click=go,
                    args=("people",),
                )
            if later:
                with st.container(key="panel-coming"):
                    st.subheader("Later this month", anchor=False)
                    st.html(
                        "".join(
                            cards.later_row_html(i, gifts.get(i["person"]["id"], [])) for i in later
                        )
                    )

# ---------- People: the list, or one person's page ----------

elif page == "people":
    pid = st.session_state.get("open_person")
    person = next((p for p in people if p["id"] == pid), None)

    if person is None:
        if not people:
            st.html(cards.empty_state_html())
            st.button(
                "+ Add your first person",
                key="add-first-people",
                type="primary",
                width="stretch",
                on_click=go,
                args=("add",),
            )
        else:
            people_box = panel(f"People · {len(people)}", "people")
            query = people_box.text_input(
                "Search", placeholder="🔍 Search people", key="search", label_visibility="collapsed"
            )
            shown = [p for p in people if query.strip().lower() in p["name"].lower()]
            shown.sort(key=lambda p: (days_until.get(p["id"], 999), p["name"]))
            if not shown:
                people_box.caption("Nobody matches that name.")
            for p in shown:
                with people_box.container(key=f"pcard-{p['id']}"):
                    card, open_btn = st.columns([5, 1], vertical_alignment="center")
                    card.html(
                        cards.person_card_html(
                            p, gifts.get(p["id"], []), days_until.get(p["id"]), today.year
                        )
                    )
                    open_btn.button(
                        "Open ›", key=f"open-{p['id']}", on_click=go, args=("people", p["id"])
                    )
    else:
        their_gifts = gifts.get(pid, [])
        name = plain(person["name"])
        st.button("← All people", key="back", type="tertiary", on_click=go, args=("people",))
        st.subheader(person["name"], anchor=False)
        facts = cards.person_facts_html(person, their_gifts, today.year)
        if facts:
            st.html(facts)

        share_col, cal_col = st.columns(2)
        share_col.link_button(
            "💬 Share ideas on WhatsApp",
            insights.whatsapp_url(insights.share_text(person, their_gifts)),
            width="stretch",
            help="Send the list to family, so nobody buys the same gift.",
        )
        if person["birthday"]:
            cal_col.download_button(
                "📅 Add to my calendar",
                calendar_ics.calendar_file([person]),
                file_name=f"{person['name']}-birthday.ics",
                mime="text/calendar",
                key=f"ics-{pid}",
                width="stretch",
                on_click="ignore",
            )

        st.button(
            f"✨ Gift ideas for {name}",
            key="ideas-for-person",
            width="stretch",
            on_click=open_ideas,
            args=(pid,),
        )

        gifts_box = panel(f"{person['name']}'s gifts", "gifts")
        gifts_box.__enter__()
        if not their_gifts:
            st.caption("No gifts yet. Add the first idea below.")
        for gift in their_gifts:
            gid = gift["id"]
            with st.form(f"gift-{gid}"):
                gift_changes = gift_fields(f"gift-{gid}", gift)
                g_save, g_delete = st.columns(2)
                save_gift = g_save.form_submit_button(
                    "Save gift", key=f"save-gift-{gid}", width="stretch", type="primary"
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
                        became_given = gift_changes["status"] == "given" != gift["status"]
                        label = insights.STATUS_LABEL[gift_changes["status"]]
                        done(
                            f'Saved "{gift_changes["title"]}" ({label}).',
                            undo=(
                                "update_gift",
                                {"id": gid, "before": body_of(gift, list(gift_changes))},
                            ),
                            celebrate=became_given,
                        )
                    if delete_gift:
                        api.delete_gift(uid, gid)
                        track("gift_deleted", status=gift["status"])
                        done(
                            f'Deleted "{gift["title"]}".',
                            undo=(
                                "delete_gift",
                                {"person_id": pid, "gift": body_of(gift, GIFT_FIELDS)},
                            ),
                        )
                except api.BackendError as exc:
                    show_error(exc)

        with st.form(f"add-gift-{pid}", clear_on_submit=True):
            st.caption("Add a gift idea")
            new_gift = gift_fields(f"add-gift-{pid}")
            submitted = st.form_submit_button(
                "Add gift", key=f"add-gift-submit-{pid}", width="stretch", type="primary"
            )
            if submitted and not new_gift["title"].strip():
                st.warning("Give the gift a name before saving.")
            elif submitted:
                try:
                    created = api.create_gift(uid, pid, new_gift)
                except api.BackendError as exc:
                    show_error(exc)
                else:
                    track("gift_added", status=created["status"], has_price=bool(created["price"]))
                    done(f"Added {created['title']} for {person['name']}.")
        gifts_box.__exit__(None, None, None)

        details_box = panel("Details", "details")
        with details_box, st.form(f"edit-{pid}"):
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
                        done(
                            f"Saved {changes['name']}.",
                            undo=(
                                "update_person",
                                {"id": pid, "before": body_of(person, PERSON_FIELDS)},
                            ),
                        )
                    if delete:
                        api.delete_person(uid, pid)
                        track("person_deleted", gifts=len(their_gifts))
                        go("people")
                        done(
                            f"Deleted {person['name']} and their gifts.",
                            undo=(
                                "delete_person",
                                {
                                    "person": body_of(person, PERSON_FIELDS),
                                    "gifts": [body_of(g, GIFT_FIELDS) for g in their_gifts],
                                },
                            ),
                        )
                except api.BackendError as exc:
                    show_error(exc)

# ---------- Calendar: the whole year, and reminders in the user's own calendar ----------

elif page == "calendar":
    soon = {item["person"]["id"] for item in upcoming}
    if not any(p["birthday"] for p in people):
        st.info("No birthdays yet. Add a birthday to someone and it shows up here.")
    else:
        year_box = panel("The year ahead", "year")
        year_box.download_button(
            "📅 Add all birthdays to my calendar",
            calendar_ics.calendar_file(people),
            file_name="giftwise-birthdays.ics",
            mime="text/calendar",
            key="ics-all",
            type="primary",
            width="stretch",
            on_click="ignore",
            help="Works with Google, Apple and Outlook calendars. Reminders a week and a day "
            "before each birthday.",
        )
        year_box.html(cards.calendar_html(people, today, soon))
    phone_notifications(uid)
    summary_html = cards.year_summary_html(insights.year_summary(all_gifts, today.year))
    if summary_html:
        st.html(summary_html)

# ---------- Ideas: AI gift ideas (the backend asks the AI service) ----------

elif page == "ideas":
    ideas_box = panel("Gift ideas by AI", "ideas")
    ideas_box.__enter__()
    st.html(cards.ideas_intro_html())
    if not people:
        st.button(
            "+ Add your first person",
            key="add-first-ideas",
            type="primary",
            width="stretch",
            on_click=go,
            args=("add",),
        )
    else:
        ideas_panel(uid, people, days_until)
    ideas_box.__exit__(None, None, None)
    st.link_button(
        "Read the perfect-gift guide",
        GUIDE_FROM_APP,
        width="stretch",
        help="What research says people appreciate, a 30-day plan and a gift compass",
    )

# ---------- Add a person ----------

elif page == "add":
    with panel("Add a person", "add"), st.form("add", clear_on_submit=True):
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
                go("home")  # straight to the countdown: the moment GiftWise is useful
                done(f"Added {created['name']}.", open_person=(created["id"], created["name"]))

# ---------- footer: privacy, and deleting all of one's data ----------

with st.container(key="footer"):
    st.markdown(
        f"[🎄 About GiftWise]({LANDING_FROM_APP}) · [🎁 Gift guide]({GUIDE_FROM_APP}) · "
        "[🔒 Privacy policy](/?embed=true&page=privacy)"
    )
    st.button(
        "Delete my data",
        key="delete-my-data",
        type="tertiary",
        on_click=lambda: st.session_state.update(confirm_delete=True),
    )
if st.session_state.get("confirm_delete"):
    with st.container(key="confirm-delete-box", border=True):
        st.markdown("**Delete all my data?**")
        st.write(
            "This deletes everyone you added and all their gifts, for good. It cannot be undone."
        )
        typed = st.text_input("Type DELETE to confirm", key="confirm-delete-text")
        yes_col, no_col = st.columns(2)
        if yes_col.button(
            "Delete everything",
            key="confirm-delete",
            type="primary",
            width="stretch",
            disabled=typed.strip() != "DELETE",
        ):
            delete_my_data(uid)
        no_col.button(
            "Cancel",
            key="cancel-delete",
            width="stretch",
            on_click=lambda: st.session_state.pop("confirm_delete", None),
        )
