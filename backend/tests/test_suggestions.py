"""POST /people/{id}/suggestions with the ai-service faked by httpx.MockTransport.

No test reaches a real ai-service or model: each test decides how the fake behaves.
"""

import json

import httpx
import pytest

import app.main as main
from app.ai_client import AIClient, get_ai_client
from app.main import app

IDEAS = [
    {
        "title": "Coffee grinder",
        "why": "They love fresh coffee.",
        "price": 180,
        "search": "grinder",
    },
    {"title": "Yoga retreat day", "why": "A day for their yoga.", "price": 200, "search": "yoga"},
    {"title": "Herbal tea set", "why": "Calm after practice.", "price": 90, "search": "tea set"},
]


@pytest.fixture
def fake_ai(client):
    """fake_ai(handler) routes the backend's ai-service calls to handler(request)."""
    calls: list[httpx.Request] = []

    def install(handler):
        def recording(request: httpx.Request) -> httpx.Response:
            calls.append(request)
            return handler(request)

        ai = AIClient(
            "http://ai-service", transport=httpx.MockTransport(recording), sleep=lambda s: None
        )
        app.dependency_overrides[get_ai_client] = lambda: ai
        return calls

    return install


def ok(request):
    return httpx.Response(200, json={"ideas": IDEAS})


@pytest.fixture
def noa(make_person, make_gift):
    person = make_person(
        name="Noa Levi",
        birthday="1996-12-10",
        interests=["yoga", "coffee"],
        dislikes=["books"],
        default_budget=200,
        notes="private: she is moving abroad",
    )
    make_gift(person["id"], title="Yoga mat", status="given", reaction="loved")
    return person


def suggest(client, person_id, **body):
    return client.post(f"/people/{person_id}/suggestions", json=body or None)


def test_ideas_come_back_and_nothing_is_saved(client, fake_ai, noa):
    calls = fake_ai(ok)
    response = suggest(client, noa["id"])
    assert response.status_code == 200
    assert [i["title"] for i in response.json()] == [i["title"] for i in IDEAS]
    assert len(calls) == 1
    gifts = client.get(f"/people/{noa['id']}/gifts").json()
    assert [g["title"] for g in gifts] == ["Yoga mat"]  # the backend saves only on request


def test_the_profile_holds_only_what_ideas_need(client, fake_ai, noa):
    calls = fake_ai(ok)
    suggest(client, noa["id"], count=3)
    sent = json.loads(calls[0].content)
    assert sent == {
        "relationship": "friend",
        "age": 30,  # turning 30 on 10 Dec 2026 (today is 1 Nov 2026 in tests)
        "interests": ["yoga", "coffee"],
        "dislikes": ["books"],
        "budget": 200,
        "past_gifts": [{"title": "Yoga mat", "status": "given", "reaction": "loved"}],
        "count": 3,
    }
    text = calls[0].content.decode()
    assert "Noa" not in text and "moving" not in text and "user-a" not in text


def test_saving_an_idea_is_an_ordinary_gift_with_source_ai(client, fake_ai, noa):
    fake_ai(ok)
    idea = suggest(client, noa["id"]).json()[0]
    saved = client.post(
        f"/people/{noa['id']}/gifts",
        json={
            "title": idea["title"],
            "description": idea["why"],
            "price": idea["price"],
            "source": "ai",
        },
    )
    assert saved.status_code == 201
    assert saved.json()["source"] == "ai"


def test_ai_down_is_503_and_everything_else_works(client, fake_ai, noa):
    def refuse(request):
        raise httpx.ConnectError("connection refused", request=request)

    calls = fake_ai(refuse)
    response = suggest(client, noa["id"])
    assert response.status_code == 503
    assert "Everything else works" in response.json()["detail"]
    assert len(calls) == 3  # 1 try + 2 retries, then give up
    assert client.get("/people").status_code == 200  # ordinary CRUD is unaffected
    assert client.post("/people", json={"name": "Dan", "relationship": "friend"}).status_code == 201


def test_busy_then_ok_is_retried(client, fake_ai, noa):
    replies = iter([httpx.Response(503, json={"detail": "AI provider busy"})])
    calls = fake_ai(lambda r: next(replies, None) or ok(r))
    assert suggest(client, noa["id"]).status_code == 200
    assert len(calls) == 2


@pytest.mark.parametrize(
    ("reply", "code"),
    [
        (httpx.Response(502, json={"detail": "AI returned invalid output"}), 502),
        (httpx.Response(200, json={"ideas": IDEAS[:1]}), 502),  # contract: at least 3
        (httpx.Response(200, json={"name": "x"}), 502),
        (httpx.Response(200, text="<html>not json</html>"), 502),
        (httpx.Response(422, json={"detail": []}), 502),  # we broke the contract
        (httpx.Response(429, json={"detail": "AI budget exceeded"}), 503),
        (httpx.Response(500, json={"detail": "AI provider failed"}), 503),
    ],
)
def test_bad_answers_are_never_retried(client, fake_ai, noa, reply, code):
    calls = fake_ai(lambda r: reply)
    assert suggest(client, noa["id"]).status_code == code
    assert len(calls) == 1


def test_timeout_is_503(client, fake_ai, noa):
    def slow(request):
        raise httpx.ReadTimeout("no answer", request=request)

    calls = fake_ai(slow)
    assert suggest(client, noa["id"]).status_code == 503
    assert len(calls) == 3


def test_daily_limit(client, fake_ai, noa, monkeypatch):
    monkeypatch.setattr(main, "AI_DAILY_LIMIT", 2)
    calls = fake_ai(ok)
    assert suggest(client, noa["id"]).status_code == 200
    assert suggest(client, noa["id"]).status_code == 200
    third = suggest(client, noa["id"])
    assert third.status_code == 429
    assert "More tomorrow" in third.json()["detail"]
    assert len(calls) == 2  # the third never reached the ai-service
    other = client.post(f"/people/{noa['id']}/suggestions", headers={"X-User": "user-b"})
    assert other.status_code == 404  # and nobody can ask about someone else's person


def test_ai_down_does_not_use_up_the_daily_limit(client, fake_ai, noa, monkeypatch):
    monkeypatch.setattr(main, "AI_DAILY_LIMIT", 1)
    fake_ai(lambda r: httpx.Response(504, json={"detail": "AI model timed out"}))
    assert suggest(client, noa["id"]).status_code == 503
    fake_ai(ok)
    assert suggest(client, noa["id"]).status_code == 200


@pytest.mark.parametrize("body", [{"count": 2}, {"count": 6}, {"model": "gpt"}])
def test_bad_request_never_reaches_the_ai(client, fake_ai, noa, body):
    calls = fake_ai(ok)
    assert suggest(client, noa["id"], **body).status_code == 422
    assert calls == []


def test_unknown_person_is_404(client, fake_ai):
    calls = fake_ai(ok)
    assert suggest(client, 999).status_code == 404
    assert calls == []
