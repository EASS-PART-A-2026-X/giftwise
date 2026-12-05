"""Data models for GiftWise.

For each entity there are several shapes, one per job:
- ...Create: what a client may send when creating (validated strictly).
- ...Update: a partial update; every field optional.
- ...Read:   what the API returns (adds id and timestamps).
- Person / Gift (table=True): the database tables.
"""

from datetime import UTC, date, datetime
from enum import StrEnum
from typing import Annotated

from pydantic import (
    AfterValidator,
    AnyHttpUrl,
    BeforeValidator,
    ConfigDict,
    StringConstraints,
    model_validator,
)
from sqlalchemy import JSON, Column, UniqueConstraint
from sqlmodel import Field, Relationship, SQLModel

MAX_MONEY = 100_000  # shekels


def utcnow() -> datetime:
    return datetime.now(UTC)


# ---------- choices ----------


class Relation(StrEnum):
    family = "family"
    partner = "partner"
    friend = "friend"
    colleague = "colleague"
    other = "other"


class Occasion(StrEnum):
    birthday = "birthday"
    anniversary = "anniversary"
    holiday = "holiday"
    wedding = "wedding"
    other = "other"


class GiftStatus(StrEnum):
    idea = "idea"
    planned = "planned"
    purchased = "purchased"
    given = "given"


class GiftSource(StrEnum):
    manual = "manual"
    ai = "ai"


class Reaction(StrEnum):
    loved = "loved"
    liked = "liked"
    meh = "meh"


# ---------- reusable field rules ----------


def _strip(value):
    """Trim surrounding spaces so "   " counts as empty."""
    return value.strip() if isinstance(value, str) else value


def _tags(values: list[str]) -> list[str]:
    """Trim each tag, drop duplicates (case-insensitive), keep the first spelling."""
    seen: set[str] = set()
    result: list[str] = []
    for raw in values:
        tag = raw.strip()
        if not 1 <= len(tag) <= 40:
            raise ValueError("each item must be 1-40 characters")
        if tag.casefold() not in seen:
            seen.add(tag.casefold())
            result.append(tag)
    if len(result) > 20:
        raise ValueError("at most 20 items")
    return result


def _not_future(value: date | None) -> date | None:
    if value is not None and value > date.today():
        raise ValueError("date cannot be in the future")
    return value


def _http_url(value: str | None) -> str | None:
    if value is None:
        return None
    return str(AnyHttpUrl(value))  # raises for anything that is not http(s)


# StringConstraints trims first, then checks the length, so "   " is reported as
# "String should have at least 1 character" (a clear message for the frontend).
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Tags = Annotated[list[str], AfterValidator(_tags)]
Birthday = Annotated[date | None, AfterValidator(_not_future)]
Money = Annotated[int, Field(ge=0, le=MAX_MONEY)]
Url = Annotated[str | None, BeforeValidator(_strip), AfterValidator(_http_url)]

STRICT = ConfigDict(extra="forbid")  # unknown fields -> 422


# ---------- Person ----------


class PersonCreate(SQLModel):
    model_config = STRICT

    name: Name
    relationship: Relation
    birthday: Birthday = None
    interests: Tags = []
    dislikes: Tags = []
    default_budget: Money | None = None
    notes: str | None = Field(default=None, max_length=2000)


class PersonUpdate(SQLModel):
    """Partial update. The merged record is re-checked with PersonCreate."""

    model_config = STRICT

    name: str | None = None
    relationship: str | None = None
    birthday: date | None = None
    interests: list[str] | None = None
    dislikes: list[str] | None = None
    default_budget: int | None = None
    notes: str | None = None


class AppUser(SQLModel, table=True):
    """One row per signed-in user: who they are, and when they were first and last here.

    Filled in by the backend on every user's first request; email and name come from the
    app (PUT /me) right after Google sign-in. Every person row points to its user.
    """

    id: str = Field(primary_key=True, max_length=255)  # same as Person.owner, e.g. google:123
    email: str | None = Field(default=None, max_length=320, index=True)
    name: str | None = Field(default=None, max_length=200)
    created_at: datetime = Field(default_factory=utcnow)
    last_seen: datetime = Field(default_factory=utcnow)


class AIUsage(SQLModel, table=True):
    """How many AI suggestion runs a user made on one day (a daily cap keeps costs bounded)."""

    __table_args__ = (UniqueConstraint("owner", "day"),)

    id: int | None = Field(default=None, primary_key=True)
    owner: str = Field(index=True, max_length=255)
    day: date
    runs: int = 0


class SuggestionsRequest(SQLModel):
    model_config = ConfigDict(extra="forbid")

    count: int = Field(default=4, ge=3, le=5)


class ProfileUpdate(SQLModel):
    email: str | None = Field(default=None, max_length=320)
    name: str | None = Field(default=None, max_length=200)


class Person(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    # Who this person belongs to: the signed-in user's id from the X-User header.
    # Never returned by the API (PersonRead leaves it out).
    owner: str = Field(default="", index=True, max_length=255, foreign_key="appuser.id")
    name: str = Field(index=True)
    relationship: Relation
    birthday: date | None = None
    interests: list[str] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    dislikes: list[str] = Field(default_factory=list, sa_column=Column(JSON, nullable=False))
    default_budget: int | None = None
    notes: str | None = None
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)

    gifts: list["Gift"] = Relationship(  # noqa: UP037 (Gift is defined below)
        back_populates="person", cascade_delete=True
    )


class PersonRead(SQLModel):
    id: int
    name: str
    relationship: Relation
    birthday: date | None
    interests: list[str]
    dislikes: list[str]
    default_budget: int | None
    notes: str | None
    created_at: datetime
    updated_at: datetime


class UpcomingBirthday(SQLModel):
    person: PersonRead
    next_birthday: date
    days_until: int
    turning: int


# ---------- Gift ----------


class GiftCreate(SQLModel):
    model_config = STRICT

    title: Title
    description: str | None = Field(default=None, max_length=1000)
    occasion: Occasion = Occasion.birthday
    occasion_date: date | None = None
    price: Money | None = None
    status: GiftStatus = GiftStatus.idea
    source: GiftSource = GiftSource.manual
    url: Url = None
    reaction: Reaction | None = None

    @model_validator(mode="after")
    def reaction_only_when_given(self):
        if self.reaction is not None and self.status != GiftStatus.given:
            raise ValueError("reaction is allowed only when status is 'given'")
        return self


class GiftUpdate(SQLModel):
    """Partial update. The merged record is re-checked with GiftCreate."""

    model_config = STRICT

    title: str | None = None
    description: str | None = None
    occasion: str | None = None
    occasion_date: date | None = None
    price: int | None = None
    status: str | None = None
    source: str | None = None
    url: str | None = None
    reaction: str | None = None


class Gift(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    person_id: int = Field(foreign_key="person.id", index=True, ondelete="CASCADE")
    title: str
    description: str | None = None
    occasion: Occasion = Occasion.birthday
    occasion_date: date | None = None
    price: int | None = None
    status: GiftStatus = GiftStatus.idea
    source: GiftSource = GiftSource.manual
    url: str | None = None
    reaction: Reaction | None = None
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)

    person: Person | None = Relationship(back_populates="gifts")


class GiftRead(SQLModel):
    id: int
    person_id: int
    title: str
    description: str | None
    occasion: Occasion
    occasion_date: date | None
    price: int | None
    status: GiftStatus
    source: GiftSource
    url: str | None
    reaction: Reaction | None
    created_at: datetime
    updated_at: datetime


# ---------- phone notifications ----------


class PushDevice(SQLModel, table=True):
    """A phone or browser that agreed to receive notifications (Web Push).

    `endpoint`, `p256dh` and `auth` come from the browser's push service: an address to
    send to and the keys to encrypt with. No name, email or phone number.
    """

    id: int | None = Field(default=None, primary_key=True)
    owner: str = Field(index=True, max_length=255)
    endpoint: str = Field(unique=True, max_length=1000)
    p256dh: str = Field(max_length=200)
    auth: str = Field(max_length=100)
    created_at: datetime = Field(default_factory=utcnow)


class LinkCode(SQLModel, table=True):
    """A short code that ties a phone to the signed-in user for 15 minutes.

    The app asks for one; the landing page's notify page sends it with the phone's push
    address. The code proves who the phone belongs to without the phone signing in.
    """

    code: str = Field(primary_key=True, max_length=12)
    owner: str = Field(index=True, max_length=255)
    expires_at: datetime


class SentNotice(SQLModel, table=True):
    """A notification already sent to a user, so a second daily run never repeats it."""

    __table_args__ = (UniqueConstraint("owner", "key"),)

    id: int | None = Field(default=None, primary_key=True)
    owner: str = Field(index=True, max_length=255)
    key: str = Field(max_length=120)
    sent_at: datetime = Field(default_factory=utcnow)


class PushKeys(SQLModel):
    p256dh: str = Field(min_length=1, max_length=200)
    auth: str = Field(min_length=1, max_length=100)


def _https(value: str) -> str:
    if not value.startswith("https://"):
        raise ValueError("must be an https:// address")
    return value  # kept exactly as the push service gave it


class PushSubscription(SQLModel):
    """What the browser's pushManager.subscribe() returns (its JSON form)."""

    endpoint: Annotated[str, Field(max_length=1000), AfterValidator(_https)]
    keys: PushKeys


class DeviceCreate(SQLModel):
    code: str = Field(min_length=4, max_length=12)
    subscription: PushSubscription


class NotificationStatus(SQLModel):
    devices: int


class HomeData(SQLModel):
    """Everything the app's pages show, in one answer (GET /home)."""

    people: list[PersonRead]
    upcoming: list[UpcomingBirthday]
    gifts: list[GiftRead]
