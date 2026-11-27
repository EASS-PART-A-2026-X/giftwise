"""AppTest runs streamlit_app.py in-process; respx fakes every backend call."""

import json

import httpx
import pytest
import respx
from streamlit.testing.v1 import AppTest

from api import BACKEND_URL as BASE  # the URL api.py really calls

APP = "../streamlit_app.py"  # resolved relative to THIS test file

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
}


@pytest.fixture
def backend():
    with respx.mock(base_url=BASE, assert_all_called=False) as mock:
        yield mock


def start_app(backend, people=(), upcoming=(), gifts=None) -> AppTest:
    """Fake the three reads the page makes on load, then run the page once."""
    gifts = gifts or {}
    backend.get("/people").mock(return_value=httpx.Response(200, json=list(people)))
    backend.get("/people/upcoming").mock(return_value=httpx.Response(200, json=list(upcoming)))
    for person in people:
        backend.get(f"/people/{person['id']}/gifts").mock(
            return_value=httpx.Response(200, json=gifts.get(person["id"], []))
        )
    # 30 s instead of the 3 s default: a cold first run can be slow.
    return AppTest.from_file(APP, default_timeout=30).run()


# ---------- states of the page ----------


def test_empty_state(backend):
    at = start_app(backend)
    assert not at.exception
    assert "No people yet" in at.info[0].value


def test_backend_down_shows_next_step_not_traceback(backend):
    backend.get("/people").mock(side_effect=httpx.ConnectError("refused"))
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert "Cannot reach the backend" in at.error[0].value
    assert "reload the page" in at.error[0].value
    assert len(at.tabs) == 0  # st.stop(): the rest of the page is not drawn


def intro_shown(at: AppTest) -> bool:
    return any('class="gw-video"' in h.proto.body for h in at.get("html"))


def html_blocks(at: AppTest) -> str:
    return "\n".join(h.proto.body for h in at.get("html"))


def test_dashboard_tiles_and_next_birthday(backend):
    upcoming = [{"person": NOA, "next_birthday": "2026-12-01", "days_until": 4, "turning": 28}]
    at = start_app(backend, [NOA], upcoming, {1: [YOGA_MAT]})
    page = html_blocks(at)
    for number, label in [(1, "People"), (1, "Birthdays in 30 days"), (1, "Gifts still to buy")]:
        assert f'<div class="gw-n">{number}</div><div class="gw-l">{label}</div>' in page
    assert "NEXT BIRTHDAY" in page and "Noa" in page and "4 days" in page
    assert "💡 idea: Yoga mat" in page  # the gift idea sits inside the big card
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


def test_user_text_in_cards_is_escaped(backend):
    sneaky = {**NOA, "name": "<b>Noa</b>"}
    gift = {**YOGA_MAT, "title": "<img src=x>"}
    upcoming = [{"person": sneaky, "next_birthday": "2026-12-01", "days_until": 4, "turning": 28}]
    at = start_app(backend, [sneaky], upcoming, {1: [gift]})
    page = html_blocks(at)
    assert "&lt;b&gt;Noa&lt;/b&gt;" in page and "<b>Noa</b>" not in page
    assert "&lt;img src=x&gt;" in page and "<img src=x>" not in page


def test_intro_plays_once_per_visit(backend):
    at = start_app(backend)
    assert intro_shown(at)
    at.run()  # any click reruns the script
    assert not intro_shown(at)


# ---------- people ----------


def test_add_person_sends_exact_json(backend):
    created = {**NOA, "birthday": None, "default_budget": None}
    post = backend.post("/people").mock(return_value=httpx.Response(201, json=created))
    at = start_app(backend)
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
    assert at.success[0].value == "Added Noa."


def test_blank_name_is_not_sent(backend):
    post = backend.post("/people").mock(return_value=httpx.Response(201, json=NOA))
    at = start_app(backend)
    at.text_input(key="add-name").input("   ")
    at.button(key="add-submit").click().run()
    assert not post.called
    assert "Give the person a name" in at.warning[0].value


def test_validation_errors_are_shown_in_words(backend):
    msg = "each item must be 1-40 characters"
    detail = [{"loc": ["body", "interests"], "msg": f"Value error, {msg}"}]
    backend.post("/people").mock(return_value=httpx.Response(422, json={"detail": detail}))
    at = start_app(backend)
    at.text_input(key="add-name").input("Noa")
    at.button(key="add-submit").click().run()
    assert not at.exception
    assert at.error[0].value == f"Please fix: interests: {msg}"


def test_lost_reply_after_a_write_says_outcome_unknown(backend):
    backend.post("/people").mock(side_effect=httpx.ReadTimeout("no reply"))
    at = start_app(backend)
    at.text_input(key="add-name").input("Noa")
    at.button(key="add-submit").click().run()
    assert not at.exception
    assert "may have been saved" in at.error[0].value  # not "cannot reach"


def test_edit_and_delete_person(backend):
    patch = backend.patch("/people/1").mock(
        return_value=httpx.Response(200, json={**NOA, "default_budget": 300})
    )
    delete = backend.delete("/people/1").mock(return_value=httpx.Response(204))
    at = start_app(backend, [NOA])
    at.number_input(key="edit-1-budget").set_value(300)
    at.button(key="save-1").click().run()
    assert json.loads(patch.calls.last.request.content)["default_budget"] == 300
    assert at.success[0].value == "Saved Noa."
    at.button(key="delete-1").click().run()
    assert delete.called
    assert at.success[0].value == "Deleted Noa and their gifts."


def test_deleted_meanwhile_shows_404_in_words(backend):
    backend.patch("/people/1").mock(
        return_value=httpx.Response(404, json={"detail": "Person not found"})
    )
    at = start_app(backend, [NOA])
    at.button(key="save-1").click().run()
    assert "Person not found" in at.error[0].value
    assert "Reload the page" in at.error[0].value


# ---------- gifts ----------


def test_add_gift_sends_exact_json(backend):
    post = backend.post("/people/1/gifts").mock(return_value=httpx.Response(201, json=YOGA_MAT))
    at = start_app(backend, [NOA])
    at.text_input(key="add-gift-1-title").input("Yoga mat")
    at.number_input(key="add-gift-1-price").set_value(150)
    at.button(key="add-gift-submit-1").click().run()
    assert json.loads(post.calls.last.request.content) == {
        "title": "Yoga mat",
        "price": 150,
        "status": "idea",
        "reaction": None,
    }
    assert at.success[0].value == "Added Yoga mat for Noa."


def test_reaction_is_sent_only_for_a_given_gift(backend):
    patch = backend.patch("/gifts/7").mock(return_value=httpx.Response(200, json=YOGA_MAT))
    at = start_app(backend, [NOA], gifts={1: [YOGA_MAT]})
    at.selectbox(key="gift-7-reaction").set_value("loved")  # status is still "idea"
    at.button(key="save-gift-7").click().run()
    assert json.loads(patch.calls.last.request.content)["reaction"] is None

    at.selectbox(key="gift-7-status").set_value("given")
    at.selectbox(key="gift-7-reaction").set_value("loved")
    at.button(key="save-gift-7").click().run()
    body = json.loads(patch.calls.last.request.content)
    assert (body["status"], body["reaction"]) == ("given", "loved")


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
    at = start_app(backend)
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
    at = start_app(backend)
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
    backend.get("/people").mock(return_value=httpx.Response(401, json={"detail": "no"}))
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert "API_TOKEN" in at.error[0].value


def test_sign_in_screen_when_login_is_on_and_nobody_signed_in(backend):
    people = backend.get("/people").mock(return_value=httpx.Response(200, json=[]))
    at = AppTest.from_file(APP, default_timeout=30)
    at.secrets["auth"] = {"redirect_uri": "http://localhost:8501/oauth2callback"}
    at.run()
    assert not at.exception
    assert at.button(key="sign-in").label == "Sign in with Google"
    assert len(at.tabs) == 0  # nothing of anyone's data
    assert not people.called  # and no backend call at all


def test_refresh_after_the_intro_goes_straight_to_the_dashboard(backend):
    at = start_app(backend)
    assert intro_shown(at)
    assert at.query_params["intro"] == "seen"  # remembered in the address

    refreshed = AppTest.from_file(APP, default_timeout=30)  # a refresh is a new session
    refreshed.query_params["intro"] = "seen"
    refreshed.run()
    assert not intro_shown(refreshed)
    assert not refreshed.exception


def test_signed_in_user_never_sees_the_intro(backend, monkeypatch):
    import auth

    monkeypatch.setattr(auth, "login_enabled", lambda: True)
    monkeypatch.setattr(auth, "current_user", lambda: {"id": "google:1", "name": "Dana"})
    at = start_app(backend)
    assert len(at.get("video")) == 0
    assert "Dana" in at.caption[0].value
