"""Every HTTP call to the GiftWise backend lives here. The UI never sees httpx.

Every call takes `user`: the signed-in user's id, sent as the X-User header, so the
backend returns only that user's data. It is a parameter on purpose: Streamlit serves
all visitors from one Python process, so a module-level "current user" would leak
between them.
"""

import copy
import os
import threading
import time
from typing import Any, TypedDict

import httpx

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
API_TOKEN = os.getenv("API_TOKEN", "")  # proves to the backend that this is our frontend
TIMEOUT = httpx.Timeout(10.0, connect=2.0)
# A sleeping free server (Render) needs up to a minute to wake; the app's first load
# waits this long once, after an ordinary attempt timed out.
WAKE_TIMEOUT = httpx.Timeout(75.0, connect=15.0)
NOT_SENT = (httpx.ConnectError, httpx.ConnectTimeout, httpx.UnsupportedProtocol)

# Speed: one connection pool for all calls (no new TLS handshake per call), and the page's
# reads kept for a minute. Any change a user makes (POST/PATCH/PUT/DELETE) drops their
# copy at once, so they always see their own changes; another device's changes show within
# CACHE_SECONDS.
CACHE_SECONDS = 60
_client = httpx.Client(timeout=TIMEOUT, limits=httpx.Limits(max_keepalive_connections=20))
_lock = threading.Lock()
_changes: dict[str, int] = {}  # user -> how many changes they made
_cache: dict[tuple, tuple[int, float, Any]] = {}  # (user, path, params) -> (changes, when, data)


def forget(user: str | None = None) -> None:
    """Drop the kept reads (of one user, or everyone's)."""
    with _lock:
        for key in [k for k in _cache if user is None or k[0] == user]:
            del _cache[key]


class Person(TypedDict):
    """One person as the backend returns it (PersonRead)."""

    id: int
    name: str
    relationship: str
    birthday: str | None
    interests: list[str]
    dislikes: list[str]
    default_budget: int | None
    notes: str | None


class Gift(TypedDict):
    """One gift as the backend returns it (GiftRead)."""

    id: int
    person_id: int
    title: str
    description: str | None
    occasion: str
    occasion_date: str | None
    price: int | None
    status: str
    source: str
    url: str | None
    reaction: str | None
    created_at: str
    updated_at: str


class Upcoming(TypedDict):
    """One entry of GET /people/upcoming."""

    person: Person
    next_birthday: str
    days_until: int
    turning: int


class BackendError(Exception):
    """Something went wrong; str(error) is a message you can show to a user."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status  # the HTTP status, when the backend answered with an error


class BackendUnavailable(BackendError):
    """Nothing reached the backend (refused, DNS, connect timeout): safe to retry."""


class BackendNoAnswer(BackendError):
    """The request was sent but no full reply came back in time: outcome unknown."""


def _field_problem(err: dict) -> str:
    """One 422 entry as words: 'name: String should have at least 1 character'."""
    msg = str(err.get("msg", "invalid value")).removeprefix("Value error, ")
    # loc looks like ["body", "name"] or ["body", "interests", 0]; ["body"] = whole record
    fields = [part for part in err.get("loc", [])[1:] if isinstance(part, str)]
    return f"{fields[-1]}: {msg}" if fields else msg


def _detail(response: httpx.Response) -> Any:
    try:
        return response.json().get("detail")
    except ValueError:
        return None


def _friendly(response: httpx.Response) -> str:
    match response.status_code:
        case 422:
            detail = response.json().get("detail", [])
            if isinstance(detail, str):
                return f"Please fix: {detail}"
            return "Please fix: " + "; ".join(_field_problem(err) for err in detail)
        case 401:
            return (
                "The backend refused this app: API_TOKEN differs between the frontend and "
                "the backend. Check both settings."
            )
        case 404:
            what = response.json().get("detail", "That item was not found")
            return f"{what}: it may have been deleted. Reload the page."
        case 429 | 502 | 503 if isinstance(_detail(response), str):
            return _detail(response)  # the backend wrote these for people (AI limits, AI down)
        case code:  # any other status; the pattern names it `code`
            return f"The backend failed ({code}). Check its logs."


def _request(method: str, path: str, user: str, **kwargs) -> httpx.Response:
    kwargs.setdefault("timeout", TIMEOUT)
    headers = {"X-User": user}
    if API_TOKEN:
        headers["Authorization"] = f"Bearer {API_TOKEN}"
    kwargs["headers"] = headers
    if method != "GET":
        with _lock:
            _changes[user] = _changes.get(user, 0) + 1  # this user's kept reads are now old
    try:
        response = _client.request(method, f"{BACKEND_URL}{path}", **kwargs)
    except NOT_SENT as exc:  # refused, DNS, connect timeout, URL without http://
        raise BackendUnavailable(
            f"Cannot reach the backend at {BACKEND_URL}. "
            "Start it (uv run fastapi dev in backend/) and reload the page."
        ) from exc
    except httpx.TransportError as exc:  # sent, but no complete reply
        if method == "GET":
            raise BackendNoAnswer(
                "The backend took too long to answer. Reload the page to try again."
            ) from exc
        raise BackendNoAnswer(
            "The backend did not answer in time. Your change may have been saved. "
            "Reload the page and check before trying again."
        ) from exc
    if response.is_error:
        raise BackendError(_friendly(response), response.status_code)
    return response


def _json(response: httpx.Response) -> Any:
    try:
        return response.json()
    except ValueError as exc:  # not JSON, e.g. an HTML page from another server
        raise BackendError(
            f"The service at {BACKEND_URL} did not answer like the GiftWise API. Check BACKEND_URL."
        ) from exc


def _cached_json(
    user: str, path: str, params: dict | None = None, timeout: httpx.Timeout = TIMEOUT
) -> Any:
    """GET, or this user's copy from the last minute if they changed nothing since."""
    key = (user, path, tuple(sorted((params or {}).items())))
    with _lock:
        changes = _changes.get(user, 0)
        kept = _cache.get(key)
    if kept and kept[0] == changes and time.monotonic() - kept[1] < CACHE_SECONDS:
        return copy.deepcopy(kept[2])
    data = _json(_request("GET", path, user, params=params, timeout=timeout))
    with _lock:
        _cache[key] = (changes, time.monotonic(), data)
    return copy.deepcopy(data)


# ---------- people ----------


def list_people(user: str) -> list[Person]:
    return _cached_json(user, "/people")


def upcoming_birthdays(user: str, days: int = 30, tz: str | None = None) -> list[Upcoming]:
    """`tz`: the user's time zone, so "today" is their day, not the server's."""
    return _cached_json(user, "/people/upcoming", {"days": days, **({"tz": tz} if tz else {})})


def create_person(user: str, person: dict) -> Person:
    return _json(_request("POST", "/people", user, json=person))


def update_person(user: str, person_id: int, changes: dict) -> Person:
    return _json(_request("PATCH", f"/people/{person_id}", user, json=changes))


def delete_person(user: str, person_id: int) -> None:
    _request("DELETE", f"/people/{person_id}", user)


def save_profile(user: str, email: str | None, name: str | None) -> None:
    """Tell the backend who this user is (their Google email and name)."""
    _request("PUT", "/me", user, json={"email": email, "name": name})


def delete_my_data(user: str) -> int:
    """Delete all of this user's people and gifts. Returns how many people were deleted."""
    return _json(_request("DELETE", "/me", user))["deleted_people"]


# ---------- gifts ----------


class Home(TypedDict):
    """GET /home: what every page shows, in one call."""

    people: list[Person]
    upcoming: list[Upcoming]
    gifts: list[Gift]


def load_home(
    user: str, days: int = 30, tz: str | None = None, timeout: httpx.Timeout = TIMEOUT
) -> Home:
    """People, upcoming birthdays and gifts in one round trip (an older backend: three).
    `tz`: the user's time zone, so "today" is their day, not the server's.
    `timeout`: WAKE_TIMEOUT when the server may be asleep."""
    params = {"days": days, **({"tz": tz} if tz else {})}
    try:
        return _cached_json(user, "/home", params, timeout)
    except BackendError as exc:
        if exc.status != 404:
            raise
    people = list_people(user)
    return {
        "people": people,
        "upcoming": upcoming_birthdays(user, days, tz),
        "gifts": all_gifts(user, people),
    }


def all_gifts(user: str, people: list[Person]) -> list[Gift]:
    """Every gift of this user in one call (an older backend: one call per person)."""
    try:
        return _cached_json(user, "/gifts")
    except BackendError as exc:
        if exc.status != 404:
            raise
        return [g for p in people for g in list_gifts(user, p["id"])]


def list_gifts(user: str, person_id: int) -> list[Gift]:
    return _json(_request("GET", f"/people/{person_id}/gifts", user))


def create_gift(user: str, person_id: int, gift: dict) -> Gift:
    return _json(_request("POST", f"/people/{person_id}/gifts", user, json=gift))


def update_gift(user: str, gift_id: int, changes: dict) -> Gift:
    return _json(_request("PATCH", f"/gifts/{gift_id}", user, json=changes))


def delete_gift(user: str, gift_id: int) -> None:
    _request("DELETE", f"/gifts/{gift_id}", user)


# ---------- phone notifications ----------


def notification_devices(user: str) -> int:
    """How many phones get this user's birthday notifications."""
    return _json(_request("GET", "/notifications", user))["devices"]


def notification_code(user: str) -> str:
    """A short code (15 minutes) the notify page uses to link a phone to this user."""
    return _json(_request("POST", "/notifications/link", user))["code"]


def notifications_off(user: str) -> int:
    """Stop notifications on every phone of this user. Returns how many were removed."""
    return _json(_request("DELETE", "/notifications/devices", user))["removed"]


# ---------- AI gift ideas ----------

# The backend waits up to ~45 s per AI attempt and may retry; never give up before it.
AI_TIMEOUT = httpx.Timeout(150.0, connect=2.0)


class GiftIdea(TypedDict):
    """One AI idea (not saved: saving is create_gift with source "ai")."""

    title: str
    why: str
    price: int
    search: str


def suggest_gifts(user: str, person_id: int, count: int = 4) -> list[GiftIdea]:
    path = f"/people/{person_id}/suggestions"
    return _json(_request("POST", path, user, json={"count": count}, timeout=AI_TIMEOUT))
