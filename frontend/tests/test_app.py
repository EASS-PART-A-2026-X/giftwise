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


def test_dashboard_shows_counts_and_upcoming_birthday(backend):
    upcoming = [{"person": NOA, "next_birthday": "2026-12-01", "days_until": 4, "turning": 28}]
    at = start_app(backend, [NOA], upcoming, {1: [YOGA_MAT]})
    assert [m.value for m in at.metric] == ["1", "1", "1"]  # people, birthdays, to buy
    texts = [md.value for md in at.markdown]
    assert any("Noa" in t and "turns **28**" in t and "in 4 days" in t for t in texts)
    assert ":gray-badge[💡 idea] Yoga mat" in texts  # the gift, with its status badge


def test_next_birthday_card_shows_first_upcoming_and_escapes_html(backend):
    sneaky = {**NOA, "name": "<b>Noa</b>"}
    upcoming = [{"person": sneaky, "next_birthday": "2026-12-01", "days_until": 4, "turning": 28}]
    at = start_app(backend, [sneaky], upcoming)
    card = next(h.proto.body for h in at.get("html") if "NEXT BIRTHDAY" in h.proto.body)
    assert "&lt;b&gt;Noa&lt;/b&gt;" in card and "<b>Noa</b>" not in card
    assert "4 days" in card and "turns 28" in card


def test_intro_plays_once_per_visit(backend):
    at = start_app(backend)
    assert len(at.get("video")) == 1
    at.run()  # any click reruns the script
    assert len(at.get("video")) == 0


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
