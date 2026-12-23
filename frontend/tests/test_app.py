"""AppTest runs streamlit_app.py in-process; respx fakes every backend call."""

import json
from datetime import date

import httpx
import pytest
import respx
from streamlit.testing.v1 import AppTest

import api
from api import BACKEND_URL as BASE  # the URL api.py really calls

APP = "../streamlit_app.py"  # resolved relative to THIS test file
THIS_YEAR = date.today().year

NOA = {
    "id": 1,
    "name": "Noa",
    "relationship": "friend",
    "birthday": "1998-12-01",
    "interests": ["yoga", "coffee"],
    "dislikes": [],
    "default_budget": 200,
    "notes": None,
}
YOGA_MAT = {
    "id": 7,
    "person_id": 1,
    "title": "Yoga mat",
    "description": None,
    "occasion": "birthday",
    "occasion_date": None,
    "price": 150,
    "status": "idea",
    "source": "manual",
    "url": None,
    "reaction": None,
    "created_at": f"{THIS_YEAR}-01-10T10:00:00",
    "updated_at": f"{THIS_YEAR}-01-10T10:00:00",
}


@pytest.fixture
def backend():
    api.forget()  # no reads kept from the last test
    with respx.mock(base_url=BASE, assert_all_called=False) as mock:
        yield mock


def start_app(backend, people=(), upcoming=(), gifts=None) -> AppTest:
    """Fake the three reads the page makes on load, then run the page once."""
    gifts = gifts or {}
    backend.get("/people").mock(return_value=httpx.Response(200, json=list(people)))
    backend.get("/people/upcoming").mock(return_value=httpx.Response(200, json=list(upcoming)))
    backend.get("/notifications").mock(return_value=httpx.Response(200, json={"devices": 0}))
    every_gift = [g for p in people for g in gifts.get(p["id"], [])]
    backend.get("/gifts").mock(return_value=httpx.Response(200, json=every_gift))
    home = {"people": list(people), "upcoming": list(upcoming), "gifts": every_gift}
    backend.get("/home").mock(return_value=httpx.Response(200, json=home))
    for person in people:
        backend.get(f"/people/{person['id']}/gifts").mock(
            return_value=httpx.Response(200, json=gifts.get(person["id"], []))
        )
    # 30 s instead of the 3 s default: a cold first run can be slow.
    return AppTest.from_file(APP, default_timeout=30).run()


def visit(at: AppTest, page: str, person: int | None = None) -> AppTest:
    """Go to a page the way the app's own buttons do."""
    at.session_state["goto"] = page
    at.session_state["open_person"] = person
    return at.run()


def navigate(at: AppTest, page: str) -> AppTest:
    """Click a page in the navigation bar, like a user."""
    return at.get("button_group")[0].set_value(page).run()


def has_button(at: AppTest, key: str) -> bool:
    return any(b.key == key for b in at.button)


def toasts(at: AppTest) -> list[str]:
    return [t.value for t in at.toast]


def undo_message(at: AppTest) -> str:
    text = " ".join(m.value for m in at.markdown if m.value.startswith("✓"))
    return text.replace("\\", "")  # markdown escapes


def intro_shown(at: AppTest) -> bool:
    return any('class="gw-video"' in h.proto.body for h in at.get("html"))


def html_blocks(at: AppTest) -> str:
    return "\n".join(h.proto.body for h in at.get("html"))


# ---------- states of the page ----------


def test_empty_state_offers_first_person_and_samples(backend):
    at = start_app(backend)
    assert not at.exception
    page = html_blocks(at)
    assert "Who's celebrating next?" in page
    assert at.button(key="add-first").label == "+ Add your first person"
    assert at.button(key="sample").label == "or try it with sample people"
    assert "Get started" in page  # the checklist, until every step is done


def test_backend_down_shows_next_step_not_traceback(backend):
    backend.get("/home").mock(side_effect=httpx.ConnectError("refused"))
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert "Cannot reach the backend" in at.error[0].value
    assert "reload the page" in at.error[0].value
    assert not has_button(at, "add-first")  # st.stop(): the rest of the page is not drawn


def test_navigation_has_five_pages(backend):
    at = start_app(backend)
    nav = at.get("button_group")[0]
    assert nav.proto.options and len(nav.proto.options) == 5
    for page in ["people", "calendar", "ideas", "add", "home"]:
        navigate(at, page)
        assert not at.exception
        assert at.session_state["page"] == page


def test_dashboard_tiles_and_next_birthday(backend):
    upcoming = [{"person": NOA, "next_birthday": "2026-12-01", "days_until": 4, "turning": 28}]
    bought = {**YOGA_MAT, "status": "purchased"}
    at = start_app(backend, [NOA], upcoming, {1: [bought]})
    page = html_blocks(at)
    for number, label in [
        ("1", "People"),
        ("1", "Birthdays in 30 days"),
        ("₪150", f"Spent in {THIS_YEAR}"),
    ]:
        assert f'<div class="gw-n">{number}</div><div class="gw-l">{label}</div>' in page
    assert "NEXT BIRTHDAY" in page and "Noa" in page and ">4 days<" in page
    assert "Bought: <bdi>Yoga mat</bdi>" in page  # the gift sits inside the big card
    assert "Budget: ₪150 of ₪200" in page
    assert "Get started" not in page  # birthday + gift: the checklist is done
    assert not [h for h in at.subheader if h.value == "Later this month"]  # nobody after Noa


def test_later_this_month_lists_everyone_after_the_first(backend):
    avi = {**NOA, "id": 2, "name": "Avi"}
    upcoming = [
        {"person": NOA, "next_birthday": "2026-12-01", "days_until": 4, "turning": 28},
        {"person": avi, "next_birthday": "2026-12-16", "days_until": 19, "turning": 35},
    ]
    at = start_app(backend, [NOA, avi], upcoming)
    assert [h.value for h in at.subheader] == ["Later this month"]
    page = html_blocks(at)
    assert "<b>Avi</b> turns 35" in page and "in 19 days" in page
    assert page.count("NEXT BIRTHDAY") == 1


def same_day(n):
    """n people whose birthday is the same day, 4 days from now."""
    people = [{**NOA, "id": i, "name": f"Friend {i}"} for i in range(1, n + 1)]
    upcoming = [
        {"person": p, "next_birthday": "2026-12-01", "days_until": 4, "turning": 30} for p in people
    ]
    return people, upcoming


def test_two_birthdays_on_the_same_day_share_the_board(backend):
    people, upcoming = same_day(2)
    later = {**NOA, "id": 9, "name": "Avi"}
    upcoming.append(
        {"person": later, "next_birthday": "2026-12-16", "days_until": 19, "turning": 35}
    )
    at = start_app(backend, [*people, later], upcoming, {1: [YOGA_MAT]})
    page = html_blocks(at)
    assert "NEXT BIRTHDAYS" in page and "2 birthdays" in page and ">4 days<" in page
    assert "Friend 1</b>" in page and "Friend 2</b>" in page
    assert "Idea: <bdi>Yoga mat</bdi>" in page  # up to 3 people: their gift ideas too
    assert "No gift ideas yet" in page  # Friend 2 has none
    assert "<b>Avi</b> turns 35" in page  # a later day stays in "Later this month"
    assert [h.value for h in at.subheader] == ["Later this month"]
    assert at.button(key="open-next").proto.label == "See them in People ›"


def test_more_than_three_on_one_day_show_names_only(backend):
    people, upcoming = same_day(10)
    at = start_app(backend, people, upcoming, {1: [YOGA_MAT]})
    page = html_blocks(at)
    assert "10 birthdays" in page
    assert all(f"Friend {i}</b>" in page for i in range(1, 11))
    assert "Yoga mat" not in page and "No gift ideas yet" not in page  # too many: names only
    assert not [h for h in at.subheader if h.value == "Later this month"]
    at.button(key="open-next").click().run()
    assert at.session_state["page"] == "people"


def test_user_text_in_cards_is_escaped(backend):
    sneaky = {**NOA, "name": "<b>Noa</b>"}
    gift = {**YOGA_MAT, "title": "<img src=x>"}
    upcoming = [{"person": sneaky, "next_birthday": "2026-12-01", "days_until": 4, "turning": 28}]
    at = start_app(backend, [sneaky], upcoming, {1: [gift]})
    for page in ["home", "people", "calendar"]:
        visit(at, page)
        html = html_blocks(at)
        assert "<b>Noa</b>" not in html and "<img src=x>" not in html
    assert "&lt;b&gt;Noa&lt;/b&gt;" in html


def test_no_intro_video(backend):
    at = start_app(backend)  # the video lives on the landing page now
    assert not intro_shown(at)


IDEAS = [
    {
        "title": "Coffee grinder",
        "why": "She loves fresh coffee.",
        "price": 180,
        "search": "grinder",
    },
    {"title": "Yoga retreat day", "why": "A day for her yoga.", "price": 200, "search": "yoga day"},
    {"title": "Herbal tea set", "why": "Calm after practice.", "price": 90, "search": "tea set"},
]


def test_ideas_page_without_people_offers_to_add_one(backend):
    at = visit(start_app(backend), "ideas")
    assert "Gift ideas by AI" in html_blocks(at)
    assert has_button(at, "add-first-ideas") and not has_button(at, "suggest")
    guide = next(b for b in at.get("link_button") if "perfect-gift" in b.proto.url)
    assert guide.proto.url == "https://giftwise-uy37.onrender.com/perfect-gift.html?from=app"


def test_ai_ideas_show_and_one_is_saved(backend):
    ask = backend.post("/people/1/suggestions").mock(return_value=httpx.Response(200, json=IDEAS))
    save = backend.post("/people/1/gifts").mock(
        return_value=httpx.Response(201, json={**YOGA_MAT, "title": "Coffee grinder"})
    )
    at = visit(start_app(backend, [NOA]), "ideas")
    at.button(key="suggest").click().run()
    assert not at.exception
    assert ask.called and json.loads(ask.calls.last.request.content) == {"count": 4}
    page = html_blocks(at)
    assert "Coffee grinder" in page and "~₪180" in page
    find = [b for b in at.get("link_button") if b.proto.label == "🔎 Find it"]
    assert len(find) == 3 and find[0].proto.url.endswith("q=grinder")
    at.button(key="save-idea-0").click().run()
    assert json.loads(save.calls.last.request.content) == {
        "title": "Coffee grinder",
        "description": "She loves fresh coffee.",
        "price": 180,
        "status": "idea",
        "source": "ai",
    }
    assert has_button(at, "saved-idea-0")  # shown as saved, cannot be saved twice


def test_ai_down_shows_a_clear_message(backend):
    backend.post("/people/1/suggestions").mock(
        return_value=httpx.Response(
            503,
            json={"detail": "The AI helper is not available right now. Everything else works."},
        )
    )
    at = visit(start_app(backend, [NOA]), "ideas")
    at.button(key="suggest").click().run()
    assert not at.exception
    assert "Everything else works" in at.error[0].value
    assert not has_button(at, "save-idea-0")


def test_ai_daily_limit_is_explained(backend):
    backend.post("/people/1/suggestions").mock(
        return_value=httpx.Response(429, json={"detail": "You used today's 10 AI suggestions."})
    )
    at = visit(start_app(backend, [NOA]), "ideas")
    at.button(key="suggest").click().run()
    assert "today's 10 AI suggestions" in at.error[0].value


def test_person_page_opens_ideas_for_that_person(backend):
    avi = {**NOA, "id": 2, "name": "Avi"}
    at = start_app(backend, [NOA, avi])
    at = visit(at, "people")
    at.button(key="open-2").click().run()
    at.button(key="ideas-for-person").click().run()
    assert at.selectbox[0].value == 2


def test_sample_people_are_added_and_can_be_undone(backend):
    ids = iter(range(10, 20))
    post = backend.post("/people").mock(
        side_effect=lambda r: httpx.Response(201, json={**NOA, "id": next(ids)})
    )
    gift_posts = backend.post(url__regex=r"/people/\d+/gifts").mock(
        return_value=httpx.Response(201, json=YOGA_MAT)
    )
    deletes = backend.delete(url__regex=r"/people/\d+").mock(return_value=httpx.Response(204))
    at = start_app(backend)
    at.button(key="sample").click().run()
    assert not at.exception
    names = [json.loads(c.request.content)["name"] for c in post.calls]
    assert names == ["Noa", "Avi", "Maya"]
    assert gift_posts.call_count == 4
    assert "Added 3 sample people" in undo_message(at)

    at.button(key="undo").click().run()
    assert [c.request.url.path for c in deletes.calls] == ["/people/10", "/people/11", "/people/12"]
    assert "Undone." in toasts(at)


# ---------- people ----------


def test_add_person_sends_exact_json(backend):
    created = {**NOA, "birthday": None, "default_budget": None}
    post = backend.post("/people").mock(return_value=httpx.Response(201, json=created))
    at = visit(start_app(backend), "add")
    at.text_input(key="add-name").input("Noa")
    at.text_input(key="add-interests").input("yoga, coffee , ")
    at.button(key="add-submit").click().run()
    assert json.loads(post.calls.last.request.content) == {
        "name": "Noa",
        "relationship": "friend",
        "birthday": None,
        "interests": ["yoga", "coffee"],
        "dislikes": [],
        "default_budget": None,
        "notes": None,
    }
    assert "Added Noa." in undo_message(at)  # the message card, with a way to open Noa
    assert at.button(key="feedback-open").label == "Open Noa ›"
    assert at.session_state["page"] == "home"  # back to the dashboard


def test_round_plus_button_opens_add_page(backend):
    at = start_app(backend)
    navigate(at, "add")  # the + in the tab bar is the navigation's "Add a person"
    assert at.session_state["page"] == "add"
    assert at.text_input(key="add-name")


def test_blank_name_is_not_sent(backend):
    post = backend.post("/people").mock(return_value=httpx.Response(201, json=NOA))
    at = visit(start_app(backend), "add")
    at.text_input(key="add-name").input("   ")
    at.button(key="add-submit").click().run()
    assert not post.called
    assert "Give the person a name" in at.warning[0].value


def test_validation_errors_are_shown_in_words(backend):
    msg = "each item must be 1-40 characters"
    detail = [{"loc": ["body", "interests"], "msg": f"Value error, {msg}"}]
    backend.post("/people").mock(return_value=httpx.Response(422, json={"detail": detail}))
    at = visit(start_app(backend), "add")
    at.text_input(key="add-name").input("Noa")
    at.button(key="add-submit").click().run()
    assert not at.exception
    assert at.error[0].value == f"Please fix: interests: {msg}"
    assert at.session_state["page"] == "add"  # stays, so the user can fix it


def test_lost_reply_after_a_write_says_outcome_unknown(backend):
    backend.post("/people").mock(side_effect=httpx.ReadTimeout("no reply"))
    at = visit(start_app(backend), "add")
    at.text_input(key="add-name").input("Noa")
    at.button(key="add-submit").click().run()
    assert not at.exception
    assert "may have been saved" in at.error[0].value  # not "cannot reach"


def test_people_list_search_and_open(backend):
    avi = {**NOA, "id": 2, "name": "Avi"}
    at = visit(start_app(backend, [NOA, avi]), "people")
    assert has_button(at, "open-1") and has_button(at, "open-2")
    at.text_input(key="search").input("av").run()
    assert not has_button(at, "open-1") and has_button(at, "open-2")
    at.text_input(key="search").input("zz").run()
    assert "Nobody matches that name." in [c.value for c in at.caption]

    at.text_input(key="search").input("").run()
    at.button(key="open-1").click().run()
    assert at.session_state["open_person"] == 1
    assert [h.value for h in at.subheader] == ["Noa"]
    at.button(key="back").click().run()
    assert at.session_state["open_person"] is None


def test_person_page_shares_and_exports(backend):
    at = visit(start_app(backend, [NOA], gifts={1: [YOGA_MAT]}), "people", 1)
    share = next(b for b in at.get("link_button") if "wa.me" in b.proto.url)
    assert "wa.me" in share.proto.url and "Yoga%20mat" in share.proto.url
    assert at.get("download_button")  # this birthday as a calendar file


def test_edit_person_then_undo(backend):
    patch = backend.patch("/people/1").mock(
        return_value=httpx.Response(200, json={**NOA, "default_budget": 300})
    )
    at = visit(start_app(backend, [NOA]), "people", 1)
    at.number_input(key="edit-1-budget").set_value(300)
    at.button(key="save-1").click().run()
    assert json.loads(patch.calls.last.request.content)["default_budget"] == 300
    assert "Saved Noa." in undo_message(at)

    at.button(key="undo").click().run()
    assert json.loads(patch.calls.last.request.content)["default_budget"] == 200  # as before
    assert "Undone." in toasts(at)


def test_delete_person_then_undo_brings_back_their_gifts(backend):
    delete = backend.delete("/people/1").mock(return_value=httpx.Response(204))
    recreate = backend.post("/people").mock(return_value=httpx.Response(201, json={**NOA, "id": 5}))
    gift_back = backend.post("/people/5/gifts").mock(
        return_value=httpx.Response(201, json=YOGA_MAT)
    )
    at = visit(start_app(backend, [NOA], gifts={1: [YOGA_MAT]}), "people", 1)
    at.button(key="delete-1").click().run()
    assert delete.called
    assert "Deleted Noa and their gifts." in undo_message(at)
    assert at.session_state["open_person"] is None  # back to the list

    at.button(key="undo").click().run()
    assert json.loads(recreate.calls.last.request.content)["name"] == "Noa"
    assert json.loads(gift_back.calls.last.request.content)["title"] == "Yoga mat"


def test_undo_offer_goes_away_when_leaving_the_page(backend):
    backend.patch("/people/1").mock(return_value=httpx.Response(200, json=NOA))
    at = visit(start_app(backend, [NOA]), "people", 1)
    at.button(key="save-1").click().run()
    assert at.button(key="undo")
    navigate(at, "calendar")
    assert at.session_state["page"] == "calendar"
    assert not has_button(at, "undo")


def test_deleted_meanwhile_shows_404_in_words(backend):
    backend.patch("/people/1").mock(
        return_value=httpx.Response(404, json={"detail": "Person not found"})
    )
    at = visit(start_app(backend, [NOA]), "people", 1)
    at.button(key="save-1").click().run()
    assert "Person not found" in at.error[0].value
    assert "Reload the page" in at.error[0].value


# ---------- gifts ----------


def test_add_gift_sends_exact_json(backend):
    post = backend.post("/people/1/gifts").mock(return_value=httpx.Response(201, json=YOGA_MAT))
    at = visit(start_app(backend, [NOA]), "people", 1)
    at.text_input(key="add-gift-1-title").input("Yoga mat")
    at.number_input(key="add-gift-1-price").set_value(150)
    at.button(key="add-gift-submit-1").click().run()
    assert json.loads(post.calls.last.request.content) == {
        "title": "Yoga mat",
        "price": 150,
        "status": "idea",
        "reaction": None,
    }
    assert "Added Yoga mat for Noa." in toasts(at)


def test_reaction_is_sent_only_for_a_given_gift(backend):
    patch = backend.patch("/gifts/7").mock(return_value=httpx.Response(200, json=YOGA_MAT))
    at = visit(start_app(backend, [NOA], gifts={1: [YOGA_MAT]}), "people", 1)
    at.selectbox(key="gift-7-reaction").set_value("loved")  # status is still "idea"
    at.button(key="save-gift-7").click().run()
    assert json.loads(patch.calls.last.request.content)["reaction"] is None

    at.selectbox(key="gift-7-status").set_value("given")
    at.selectbox(key="gift-7-reaction").set_value("loved")
    at.button(key="save-gift-7").click().run()
    body = json.loads(patch.calls.last.request.content)
    assert (body["status"], body["reaction"]) == ("given", "loved")
    assert at.get("balloons")  # a gift given is worth celebrating


def test_gift_change_can_be_undone(backend):
    patch = backend.patch("/gifts/7").mock(return_value=httpx.Response(200, json=YOGA_MAT))
    at = visit(start_app(backend, [NOA], gifts={1: [YOGA_MAT]}), "people", 1)
    at.selectbox(key="gift-7-status").set_value("purchased")
    at.button(key="save-gift-7").click().run()
    assert '"Yoga mat" (Bought)' in undo_message(at)
    at.button(key="undo").click().run()
    assert json.loads(patch.calls.last.request.content)["status"] == "idea"


def test_deleted_gift_can_be_undone(backend):
    backend.delete("/gifts/7").mock(return_value=httpx.Response(204))
    back = backend.post("/people/1/gifts").mock(return_value=httpx.Response(201, json=YOGA_MAT))
    at = visit(start_app(backend, [NOA], gifts={1: [YOGA_MAT]}), "people", 1)
    at.button(key="delete-gift-7").click().run()
    at.button(key="undo").click().run()
    assert json.loads(back.calls.last.request.content)["title"] == "Yoga mat"


# ---------- calendar ----------


def test_calendar_shows_the_year_and_offers_reminders(backend):
    given = {**YOGA_MAT, "status": "given", "reaction": "loved"}
    at = visit(start_app(backend, [NOA], gifts={1: [given]}), "calendar")
    page = html_blocks(at)
    assert "Noa" in page and "Dec" in page
    assert f"YOUR {THIS_YEAR} IN GIFTS" in page and "loved" in page
    assert at.get("download_button")


def test_calendar_without_birthdays_says_how_to_fill_it(backend):
    at = visit(start_app(backend, [{**NOA, "birthday": None}]), "calendar")
    assert "No birthdays yet" in at.info[0].value


# ---------- analytics ----------


@pytest.fixture
def events(monkeypatch):
    """Record analytics events instead of sending them."""
    import analytics

    sent = []
    monkeypatch.setattr(
        analytics, "track", lambda visitor, event, props: sent.append((event, props))
    )
    return sent


def test_analytics_events_have_no_personal_data(backend, events):
    backend.post("/people").mock(return_value=httpx.Response(201, json=NOA))
    at = visit(start_app(backend), "add")
    at.text_input(key="add-name").input("Noa")
    at.button(key="add-submit").click().run()
    names = [e for e, _ in events]
    assert names[0] == "app_opened" and "person_added" in names
    added = dict(events)["person_added"]
    assert added == {"relationship": "friend", "has_birthday": True, "interests": 2}
    assert "Noa" not in repr(events)  # never the name


def test_errors_are_tracked_by_kind(backend, events):
    detail = [{"loc": ["body", "name"], "msg": "too long"}]
    backend.post("/people").mock(return_value=httpx.Response(422, json={"detail": detail}))
    at = visit(start_app(backend), "add")
    at.text_input(key="add-name").input("Noa")
    at.button(key="add-submit").click().run()
    assert ("error_shown", {"kind": "BackendError", "status": 422}) in events


def test_analytics_is_off_without_a_key():
    import analytics

    assert not analytics.enabled()  # tests run without POSTHOG_API_KEY: nothing is sent


# ---------- users and sign-in ----------


def test_every_call_says_who_the_user_is(backend):
    at = start_app(backend, [NOA], gifts={1: [YOGA_MAT]})
    assert not at.exception
    sent = [call.request for call in backend.calls]
    assert sent and all(r.headers["X-User"] == "local" for r in sent)
    assert all("Authorization" not in r.headers for r in sent)  # no token set in tests


def test_api_token_is_sent_when_set(backend, monkeypatch):
    import api

    monkeypatch.setattr(api, "API_TOKEN", "s3cret")
    start_app(backend)
    assert backend.calls.last.request.headers["Authorization"] == "Bearer s3cret"


def test_wrong_token_is_explained(backend):
    backend.get("/home").mock(return_value=httpx.Response(401, json={"detail": "no"}))
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert "API_TOKEN" in at.error[0].value


def test_sign_in_screen_when_login_is_on_and_nobody_signed_in(backend):
    people = backend.get("/people").mock(return_value=httpx.Response(200, json=[]))
    at = AppTest.from_file(APP, default_timeout=30)
    at.secrets["auth"] = {"redirect_uri": "http://localhost:8501/oauth2callback"}
    at.run()
    assert not at.exception
    assert at.button(key="sign-in").label == "Sign in with Google"
    page = html_blocks(at)
    assert "Welcome back to the people who matter." in page and "Big days." in page
    assert at.get("link_button")[0].proto.url == "https://giftwise-uy37.onrender.com/?from=signin"
    assert not at.get("button_group")  # no navigation, nothing of anyone's data
    assert not people.called  # and no backend call at all


def test_signed_in_user_never_sees_the_intro(backend, monkeypatch):
    import auth

    monkeypatch.setattr(auth, "login_enabled", lambda: True)
    monkeypatch.setattr(auth, "current_user", lambda: {"id": "google:1", "name": "Dana"})
    at = start_app(backend)
    assert not intro_shown(at)
    assert "Dana" in at.caption[0].value


def test_privacy_policy_is_open_to_everyone(backend):
    people = backend.get("/people").mock(return_value=httpx.Response(200, json=[]))
    at = AppTest.from_file(APP, default_timeout=30)
    at.secrets["auth"] = {"redirect_uri": "http://localhost:8501/oauth2callback"}
    at.query_params["page"] = "privacy"
    at.run()
    assert not at.exception
    assert "Privacy policy" in at.markdown[0].value
    assert not has_button(at, "sign-in")  # no sign-in needed to read it
    assert not intro_shown(at)
    assert not people.called


# ---------- deleting all of one's data ----------


def test_delete_my_data_needs_typing_delete(backend):
    wipe = backend.delete("/me").mock(return_value=httpx.Response(200, json={"deleted_people": 1}))
    at = start_app(backend, [NOA])
    at.button(key="delete-my-data").click().run()
    assert at.button(key="confirm-delete").disabled  # nothing typed yet
    at.text_input(key="confirm-delete-text").input("delete please").run()
    assert at.button(key="confirm-delete").disabled
    at.text_input(key="confirm-delete-text").input("DELETE").run()
    assert not at.button(key="confirm-delete").disabled
    at.button(key="confirm-delete").click().run()
    assert wipe.called
    assert "Deleted all your data (1 people)." in toasts(at)
    assert not has_button(at, "undo")  # for good: no Undo
    assert not has_button(at, "confirm-delete")  # the box closed


def test_delete_my_data_can_be_cancelled(backend):
    wipe = backend.delete("/me").mock(return_value=httpx.Response(200, json={"deleted_people": 0}))
    at = start_app(backend, [NOA])
    at.button(key="delete-my-data").click().run()
    at.button(key="cancel-delete").click().run()
    assert not has_button(at, "confirm-delete")
    assert not wipe.called


def test_signed_in_user_is_signed_out_after_deleting(backend, monkeypatch):
    import auth

    backend.delete("/me").mock(return_value=httpx.Response(200, json={"deleted_people": 0}))
    signed_out = []
    monkeypatch.setattr(auth, "login_enabled", lambda: True)
    monkeypatch.setattr(auth, "current_user", lambda: {"id": "google:1", "name": "Dana"})
    monkeypatch.setattr(auth, "sign_out", lambda: signed_out.append(True))
    at = start_app(backend)
    at.button(key="delete-my-data").click().run()
    at.text_input(key="confirm-delete-text").input("DELETE").run()
    at.button(key="confirm-delete").click().run()
    assert signed_out == [True]
    assert backend.calls.last.request.headers["X-User"] == "google:1"


def test_footer_links_to_the_privacy_policy(backend):
    at = start_app(backend)
    assert any("(/?embed=true&page=privacy)" in m.value for m in at.markdown)
    assert any("(https://giftwise-uy37.onrender.com/?from=app)" in m.value for m in at.markdown)
    assert any(
        "(https://giftwise-uy37.onrender.com/perfect-gift.html?from=app)" in m.value
        for m in at.markdown
    )
    home = at.get("link_button")[0]  # "← GiftWise home" at the top
    assert (home.proto.label, home.proto.url) == (
        "← GiftWise home",
        "https://giftwise-uy37.onrender.com/?from=app",
    )


# ---------- the landing page's "Try it in 10 seconds" ----------


def test_sample_link_fills_an_empty_list_once(backend):
    ids = iter(range(10, 20))
    post = backend.post("/people").mock(
        side_effect=lambda r: httpx.Response(201, json={**NOA, "id": next(ids)})
    )
    backend.post(url__regex=r"/people/\d+/gifts").mock(
        return_value=httpx.Response(201, json=YOGA_MAT)
    )
    backend.get("/people").mock(return_value=httpx.Response(200, json=[]))
    backend.get("/people/upcoming").mock(return_value=httpx.Response(200, json=[]))
    backend.get("/gifts").mock(return_value=httpx.Response(200, json=[]))
    backend.get("/home").mock(return_value=httpx.Response(404, json={"detail": "Not Found"}))
    at = AppTest.from_file(APP, default_timeout=30)
    at.query_params["sample"] = "1"
    at.run()
    assert not at.exception
    assert post.call_count == 3  # Noa, Avi, Maya
    assert "sample" not in at.query_params  # a refresh does not add them again
    assert "Added 3 sample people" in undo_message(at)


def test_sample_link_leaves_a_list_that_has_people(backend):
    post = backend.post("/people").mock(return_value=httpx.Response(201, json=NOA))
    backend.get("/people").mock(return_value=httpx.Response(200, json=[NOA]))
    backend.get("/people/upcoming").mock(return_value=httpx.Response(200, json=[]))
    backend.get("/gifts").mock(return_value=httpx.Response(200, json=[]))
    backend.get("/home").mock(return_value=httpx.Response(404, json={"detail": "Not Found"}))
    at = AppTest.from_file(APP, default_timeout=30)
    at.query_params["sample"] = "1"
    at.run()
    assert not post.called
    assert "sample" not in at.query_params


# ---------- phone notifications ----------


def test_calendar_offers_phone_notifications(backend):
    backend.post("/notifications/link").mock(
        return_value=httpx.Response(200, json={"code": "ABC234", "expires_in": 900})
    )
    at = visit(start_app(backend, [NOA]), "calendar")
    assert has_button(at, "notify-on") and not has_button(at, "notify-off")
    at.button(key="notify-on").click().run()
    assert not at.exception
    assert "ABC234" in " ".join(m.value for m in at.markdown)
    link = [b for b in at.get("link_button") if b.proto.label == "Open on this phone"]
    assert link and link[0].proto.url.endswith("/notify.html?code=ABC234")


def test_phone_notifications_can_be_turned_off(backend):
    at = start_app(backend, [NOA])
    backend.get("/notifications").mock(return_value=httpx.Response(200, json={"devices": 2}))
    off = backend.delete("/notifications/devices").mock(
        return_value=httpx.Response(200, json={"removed": 2})
    )
    at = visit(at, "calendar")
    assert "2 phones" in " ".join(c.value for c in at.caption)
    at.button(key="notify-off").click().run()
    assert off.called
    assert "Phone notifications are off." in toasts(at) + [s.value for s in at.success]


def test_notifications_card_survives_a_backend_error(backend):
    at = start_app(backend, [NOA])
    backend.get("/notifications").mock(return_value=httpx.Response(500, json={"detail": "x"}))
    at = visit(at, "calendar")
    assert not at.exception
    assert "Couldn't check phone notifications" in " ".join(c.value for c in at.caption)


def test_save_profile_sends_email_and_name(backend):
    import api

    route = backend.put("/me").mock(return_value=httpx.Response(200, json={"status": "saved"}))
    api.save_profile("google:1", "noa@example.com", "Noa Levi")
    sent = route.calls.last.request
    assert sent.headers["X-User"] == "google:1"
    assert json.loads(sent.content) == {"email": "noa@example.com", "name": "Noa Levi"}


def test_local_user_sends_no_profile(backend):
    profile = backend.put("/me")
    start_app(backend, [NOA])
    assert not profile.called  # sign-in is off: no email to save


# ---------- speed: one call for all gifts, reads kept until something changes ----------


def test_page_loads_all_gifts_in_one_call(backend):
    one_by_one = backend.get(url__regex=r"/people/\d+/gifts$")
    at = start_app(backend, [NOA, {**NOA, "id": 2, "name": "Dan"}], gifts={1: [YOGA_MAT]})
    assert not at.exception
    assert not one_by_one.called


def test_reads_are_kept_until_a_change(backend):
    people = backend.get("/people").mock(return_value=httpx.Response(200, json=[NOA]))
    backend.get("/people/upcoming").mock(return_value=httpx.Response(200, json=[]))
    backend.get("/gifts").mock(return_value=httpx.Response(200, json=[]))
    api.list_people("u")
    api.list_people("u")
    assert people.call_count == 1  # the second read came from the kept copy
    backend.patch("/people/1").mock(return_value=httpx.Response(200, json=NOA))
    api.update_person("u", 1, {"name": "Noa"})
    api.list_people("u")
    assert people.call_count == 2  # a change drops the kept copy
    api.list_people("someone-else")
    assert people.call_count == 3  # never shared between users


def test_old_backend_without_all_gifts_still_works(backend):
    backend.get("/gifts").mock(return_value=httpx.Response(404, json={"detail": "Not Found"}))
    backend.get("/people/1/gifts").mock(return_value=httpx.Response(200, json=[YOGA_MAT]))
    assert api.all_gifts("u", [NOA]) == [YOGA_MAT]


def test_phones_get_a_still_background():
    import background

    # the moving scene is drawn only on wider screens; a phone's card covers it anyway
    phone = background._CSS.split("@media (max-width: 640px)")[1]
    assert ".stApp { background: #F7F1E3 !important; }" in phone


def test_page_loads_with_one_call(backend):
    at = start_app(backend, [NOA], gifts={1: [YOGA_MAT]})
    assert not at.exception
    reads = [c.request.url.path for c in backend.calls if c.request.method == "GET"]
    assert reads.count("/home") == 1
    assert "/people" not in reads and "/gifts" not in reads  # all inside /home


def test_older_backend_without_home_still_works(backend):
    backend.get("/home").mock(return_value=httpx.Response(404, json={"detail": "Not Found"}))
    backend.get("/people").mock(return_value=httpx.Response(200, json=[NOA]))
    backend.get("/people/upcoming").mock(return_value=httpx.Response(200, json=[]))
    backend.get("/gifts").mock(return_value=httpx.Response(200, json=[YOGA_MAT]))
    assert api.load_home("u") == {"people": [NOA], "upcoming": [], "gifts": [YOGA_MAT]}


def test_home_asks_for_the_users_day(backend):
    route = backend.get("/home").mock(
        return_value=httpx.Response(200, json={"people": [], "upcoming": [], "gifts": []})
    )
    api.load_home("u", 30, "Asia/Jerusalem")
    assert route.calls.last.request.url.params["tz"] == "Asia/Jerusalem"


def test_today_is_the_users_day_not_the_servers(monkeypatch):
    import insights

    real = insights.datetime

    class LateEvening(real):  # 22:42 UTC on 5 Dec = 00:42 on 6 Dec in Israel
        @classmethod
        def now(cls, tz=None):
            return real(2026, 12, 5, 22, 42, tzinfo=insights.timezone.utc).astimezone(tz)

    monkeypatch.setattr(insights, "datetime", LateEvening)
    assert insights.today_in("Asia/Jerusalem") == date(2026, 12, 6)
    assert insights.today_in(None) == date(2026, 12, 6)  # the default is Israel
    assert insights.today_in("America/New_York") == date(2026, 12, 5)
    assert insights.today_in("Not/AZone") == date(2026, 12, 6)


def test_a_sleeping_server_is_waited_for_once(backend):
    asleep = {"calls": 0}

    def wake(request):
        asleep["calls"] += 1
        if asleep["calls"] == 1:
            raise httpx.ReadTimeout("still waking up", request=request)
        return httpx.Response(200, json={"people": [NOA], "upcoming": [], "gifts": []})

    route = backend.get("/home").mock(side_effect=wake)
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception and not at.error  # no "took too long" message
    assert route.call_count == 2
    assert route.calls.last.request.extensions["timeout"]["read"] == 75.0


def test_a_server_that_never_wakes_still_explains(backend):
    backend.get("/home").mock(side_effect=httpx.ReadTimeout("asleep"))
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert "took too long" in at.error[0].value


# ---------- day and night ----------


def test_night_theme_is_one_click_and_stays_in_the_address(backend):
    at = start_app(backend)
    assert "--ink" not in html_blocks(at)  # day by default
    at.button(key="theme-dark").click().run()
    assert at.session_state["theme"] == "dark"
    assert at.query_params["theme"] == "dark"
    assert "--ink" in html_blocks(at)  # the night CSS is on the page
    at.button(key="theme-light").click().run()
    assert "--ink" not in html_blocks(at)


def test_open_button_on_the_message_opens_the_new_person(backend):
    backend.post("/people").mock(return_value=httpx.Response(201, json=NOA))
    at = visit(start_app(backend, people=[NOA]), "add")
    at.text_input(key="add-name").input("Noa")
    at.button(key="add-submit").click().run()
    at.button(key="feedback-open").click().run()
    assert at.session_state["page"] == "people"
    assert at.session_state["open_person"] == 1
    assert [h.value for h in at.subheader] == ["Noa"]
