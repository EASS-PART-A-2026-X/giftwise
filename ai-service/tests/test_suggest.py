"""POST /suggest: the contract, the rules code enforces, and every way the model can fail.

No test calls a real model: the offline baseline, FunctionModel and TestModel stand in.
"""

import asyncio

import pytest
from pydantic_ai import ModelAPIError, ModelHTTPError, ModelResponse, ToolCallPart
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.models.test import TestModel

import app.main as main
from app.agent import suggest_agent

GOOD = [
    {
        "title": "Coffee grinder",
        "why": "They love fresh coffee.",
        "price": 180,
        "search": "grinder",
    },
    {
        "title": "Yoga retreat day",
        "why": "A day for their yoga.",
        "price": 200,
        "search": "yoga day",
    },
    {"title": "Herbal tea set", "why": "Calm after practice.", "price": 90, "search": "tea set"},
]


def answers(*replies, seen=None):
    """A FunctionModel that gives these idea lists in turn (the last one repeats)."""
    replies = list(replies)

    def reply(messages, info):
        if seen is not None:
            seen.append(messages)
        ideas = replies.pop(0) if len(replies) > 1 else replies[0]
        return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {"ideas": ideas})])

    return FunctionModel(reply)


def fails_with(error):
    def reply(messages, info):
        raise error

    return FunctionModel(reply)


def test_health_names_the_provider_only(client):
    assert client.get("/health").json() == {"status": "ok", "provider": "offline"}


def test_offline_model_gives_valid_ideas(client, profile):
    response = client.post("/suggest", json=profile)
    assert response.status_code == 200
    ideas = response.json()["ideas"]
    assert len(ideas) == 3
    assert all(i["price"] <= 200 for i in ideas)
    assert not any("book" in i["title"].lower() for i in ideas)  # a dislike
    assert "Yoga mat" not in [i["title"] for i in ideas]  # a past gift


@pytest.mark.parametrize(
    "change",
    [
        {"name": "Noa"},  # names are never part of the contract
        {"count": 9},
        {"relationship": "boss"},
        {"budget": 0},
        {"interests": ["x" * 61]},
        {"past_gifts": [{"title": "Mat", "status": "lost"}]},
    ],
)
def test_bad_profiles_never_reach_the_model(client, profile, change):
    seen = []
    with suggest_agent.override(model=answers(GOOD, seen=seen)):
        response = client.post("/suggest", json={**profile, **change})
    assert response.status_code == 422
    assert seen == []


def test_good_answer_from_a_model(client, profile):
    with suggest_agent.override(model=answers(GOOD)):
        response = client.post("/suggest", json=profile)
    assert response.status_code == 200
    assert [i["title"] for i in response.json()["ideas"]] == [i["title"] for i in GOOD]


@pytest.mark.parametrize(
    ("bad", "reason"),
    [
        ([{**GOOD[0], "price": 900}, *GOOD[1:]], "over the budget"),
        ([{**GOOD[0], "title": "Poetry books"}, *GOOD[1:]], "related to a dislike"),
        ([{**GOOD[0], "title": "Yoga mats"}, *GOOD[1:]], "past gift"),
        ([GOOD[0], GOOD[0], GOOD[2]], "appears twice"),
        (GOOD[:2] + GOOD[:0] + [GOOD[2], {**GOOD[2], "title": "Mug"}], "exactly 3"),
    ],
)
def test_rule_breaks_get_another_turn_with_the_reason(client, profile, bad, reason):
    seen = []
    with suggest_agent.override(model=answers(bad, GOOD, seen=seen)):
        response = client.post("/suggest", json=profile)
    assert response.status_code == 200
    assert len(seen) == 2  # the first answer was refused once
    feedback = " ".join(str(getattr(p, "content", "")) for p in seen[1][-1].parts)
    assert reason in feedback  # the model is told what to fix


def test_still_invalid_after_retries_is_502(client, profile):
    over = [{**i, "price": 999} for i in GOOD]
    with suggest_agent.override(model=answers(over)):
        response = client.post("/suggest", json=profile)
    assert response.status_code == 502
    assert response.json() == {"detail": "AI returned invalid output"}


def test_schema_nonsense_from_test_model_is_refused(client, profile):
    # TestModel invents minimal data ("aa", price 0, three equal titles): valid JSON
    # schema, but our rules refuse it, so it never reaches the backend.
    with suggest_agent.override(model=TestModel()):
        assert client.post("/suggest", json=profile).status_code == 502


def test_usage_limit_is_429(client, profile, monkeypatch):
    from pydantic_ai import UsageLimits

    monkeypatch.setattr(main, "LIMITS", UsageLimits(request_limit=1))
    over = [{**i, "price": 999} for i in GOOD]  # forces a second request
    with suggest_agent.override(model=answers(over)):
        response = client.post("/suggest", json=profile)
    assert response.status_code == 429
    assert response.json() == {"detail": "AI budget exceeded"}


@pytest.mark.parametrize(
    ("error", "code", "detail"),
    [
        (ModelHTTPError(401, "gemini"), 500, "AI model misconfigured"),
        (ModelHTTPError(429, "gemini"), 503, "AI provider busy"),
        (ModelHTTPError(500, "gemini"), 500, "AI provider failed"),
        (ModelAPIError("ollama", "connection refused"), 500, "AI provider failed"),
    ],
)
def test_provider_failures_are_mapped(client, profile, error, code, detail):
    with suggest_agent.override(model=fails_with(error)):
        response = client.post("/suggest", json=profile)
    assert (response.status_code, response.json()) == (code, {"detail": detail})


def test_slow_model_is_504(client, profile, monkeypatch):
    monkeypatch.setattr(main, "MODEL_TIMEOUT_SECONDS", 0.05)

    async def slow(messages, info):
        await asyncio.sleep(1)

    with suggest_agent.override(model=FunctionModel(slow)):
        response = client.post("/suggest", json=profile)
    assert response.status_code == 504
    assert response.json() == {"detail": "AI model timed out"}
