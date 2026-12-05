"""Every HTTP call to the GiftWise backend lives here. The UI never sees httpx.

Every call takes `user`: the signed-in user's id, sent as the X-User header, so the
backend returns only that user's data. It is a parameter on purpose: Streamlit serves
all visitors from one Python process, so a module-level "current user" would leak
between them.
"""

import os
from typing import Any, TypedDict

import httpx

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
API_TOKEN = os.getenv("API_TOKEN", "")  # proves to the backend that this is our frontend
TIMEOUT = httpx.Timeout(10.0, connect=2.0)
NOT_SENT = (httpx.ConnectError, httpx.ConnectTimeout, httpx.UnsupportedProtocol)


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
        case code:  # any other status; the pattern names it `code`
            return f"The backend failed ({code}). Check its logs."


def _request(method: str, path: str, user: str, **kwargs) -> httpx.Response:
    kwargs.setdefault("timeout", TIMEOUT)
    headers = {"X-User": user}
    if API_TOKEN:
        headers["Authorization"] = f"Bearer {API_TOKEN}"
    kwargs["headers"] = headers
    try:
        response = httpx.request(method, f"{BACKEND_URL}{path}", **kwargs)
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


# ---------- people ----------


def list_people(user: str) -> list[Person]:
    return _json(_request("GET", "/people", user))


def upcoming_birthdays(user: str, days: int = 30) -> list[Upcoming]:
    return _json(_request("GET", "/people/upcoming", user, params={"days": days}))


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
