"""Backend -> ai-service client: explicit timeouts, bounded retries at one layer, typed errors.

The ai-service only proposes gift ideas; it never sees the database. This module turns a
person into the profile the ai-service accepts (no name, birthday, notes or owner), and
the ai-service's answer into validated ideas.
"""

import os
import time
from collections.abc import Callable, Iterator
from datetime import date
from typing import Annotated

import httpx
from fastapi import Depends
from pydantic import BaseModel, Field, ValidationError

from .birthdays import next_birthday
from .models import MAX_MONEY, Person

AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://localhost:8001")
# Connect fast; let the model think. The ai-service gives up at 40 s, so it answers first.
# A host that wakes a sleeping service (Render's free plan) can need more: AI_READ_TIMEOUT.
TIMEOUT = httpx.Timeout(
    connect=5.0, read=float(os.getenv("AI_READ_TIMEOUT", "45")), write=5.0, pool=2.0
)
ATTEMPTS = 3  # 1 try + 2 retries, only for "busy" / "timed out" / unreachable
TRANSIENT_STATUS = {503, 504}


class GiftIdea(BaseModel):
    """The ai-service contract: one idea in POST /suggest's answer."""

    title: str = Field(min_length=2, max_length=80)
    why: str = Field(min_length=5, max_length=300)
    price: int = Field(ge=0, le=MAX_MONEY)
    search: str = Field(min_length=2, max_length=80)


class GiftIdeas(BaseModel):
    ideas: list[GiftIdea] = Field(min_length=3, max_length=5)


class AIServiceUnavailable(Exception):
    """ai-service unreachable, timing out, busy, out of budget or failing with a 5xx."""


class AIServiceBadOutput(Exception):
    """ai-service answered, but not with something we can use."""


def profile_for(person: Person, today: date, count: int) -> dict:
    """What the ai-service may know about a person: only what gift ideas need."""
    age = None
    if person.birthday is not None:
        age = next_birthday(person.birthday, today).year - person.birthday.year
        age = age if 0 <= age <= 130 else None
    newest_first = sorted(person.gifts, key=lambda g: g.created_at, reverse=True)
    return {
        "relationship": str(person.relationship),
        "age": age,
        "interests": [w.strip()[:60] for w in person.interests if w.strip()][:20],
        "dislikes": [w.strip()[:60] for w in person.dislikes if w.strip()][:20],
        "budget": person.default_budget or None,  # 0 means "not set" for ideas
        "past_gifts": [
            {"title": g.title, "status": str(g.status), "reaction": g.reaction}
            for g in newest_first[:30]
        ],
        "count": count,
    }


def _transient(exc: Exception) -> bool:
    if isinstance(exc, (httpx.TimeoutException, httpx.ConnectError)):
        return True
    return isinstance(exc, httpx.HTTPStatusError) and exc.response.status_code in TRANSIENT_STATUS


class AIClient:
    def __init__(
        self,
        base_url: str = AI_SERVICE_URL,
        transport: httpx.BaseTransport | None = None,  # tests pass MockTransport
        sleep: Callable[[float], None] = time.sleep,  # tests pass a no-op
    ) -> None:
        self._http = httpx.Client(base_url=base_url, timeout=TIMEOUT, transport=transport)
        self._sleep = sleep

    def close(self) -> None:
        self._http.close()

    def _post(self, profile: dict) -> httpx.Response:
        for attempt in range(1, ATTEMPTS + 1):
            try:
                response = self._http.post("/suggest", json=profile)
                response.raise_for_status()
                return response
            except httpx.HTTPError as exc:
                if attempt == ATTEMPTS or not _transient(exc):
                    raise
                self._sleep(0.5 * 2 ** (attempt - 1))  # 0.5 s, then 1 s
        raise AssertionError("unreachable")

    def suggest(self, profile: dict) -> list[GiftIdea]:
        try:
            response = self._post(profile)
        except httpx.HTTPStatusError as exc:
            code = exc.response.status_code
            # 502: still invalid after the agent's retries; other 4xx: our request broke
            # the contract. 429 (AI budget), 500, and 503/504 after retries: unavailable.
            if code == 502 or (code < 500 and code != 429):
                raise AIServiceBadOutput(f"ai-service returned {code}") from exc
            raise AIServiceUnavailable(f"ai-service returned {code}") from exc
        except httpx.HTTPError as exc:  # timeouts, refused connections, DNS
            raise AIServiceUnavailable(f"ai-service unreachable: {exc!r}") from exc
        try:
            return GiftIdeas.model_validate_json(response.content).ideas
        except ValidationError as exc:
            raise AIServiceBadOutput("ai-service response broke the contract") from exc


def get_ai_client() -> Iterator[AIClient]:
    client = AIClient()
    try:
        yield client
    finally:
        client.close()


AIClientDep = Annotated[AIClient, Depends(get_ai_client)]
