"""GiftWise backend: people, their gifts, and upcoming birthdays."""

import json
import os
import secrets
from collections.abc import Callable
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import (
    Depends,
    FastAPI,
    Header,
    HTTPException,
    Path,
    Query,
    Response,
    status,
)
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from sqlmodel import Session, SQLModel, col, select

from .ai_client import (
    AIClientDep,
    AIServiceBadOutput,
    AIServiceUnavailable,
    GiftIdea,
    profile_for,
)
from .birthdays import next_birthday
from .db import get_session, init_db
from .models import (
    AIUsage,
    AppUser,
    DeviceCreate,
    Gift,
    GiftCreate,
    GiftRead,
    GiftStatus,
    GiftUpdate,
    HomeData,
    LinkCode,
    NotificationStatus,
    Person,
    PersonCreate,
    PersonRead,
    PersonUpdate,
    ProfileUpdate,
    PushDevice,
    Relation,
    SentNotice,
    SuggestionsRequest,
    UpcomingBirthday,
    utcnow,
)
from .notifications import Notice, Someone, notices_for


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # create tables if they do not exist yet
    yield


app = FastAPI(title="GiftWise API", version="0.1.0", lifespan=lifespan)

# The landing page's notify page (another site) registers phones straight with the backend.
LANDING_ORIGIN = os.getenv("LANDING_ORIGIN", "https://giftwise-uy37.onrender.com")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[LANDING_ORIGIN, "http://localhost:8080"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

SessionDep = Annotated[Session, Depends(get_session)]
# SQLite stores ids as signed 64-bit integers; larger numbers would crash the query.
IdPath = Annotated[int, Path(ge=1, le=2**63 - 1)]


DEFAULT_TIMEZONE = ZoneInfo(os.getenv("APP_TIMEZONE", "Asia/Jerusalem"))


def get_today(
    tz: Annotated[
        str | None,
        Query(max_length=64, description="The user's time zone, e.g. Asia/Jerusalem"),
    ] = None,
) -> date:
    """Today's date where the user is, not where the server is (Render runs on UTC, so
    between midnight and 2 a.m. in Israel the server still says "yesterday").
    A dependency, so tests can pin it to a fixed day."""
    try:
        zone = ZoneInfo(tz) if tz else DEFAULT_TIMEZONE
    except ValueError, KeyError:  # not a known time zone name: use the default
        zone = DEFAULT_TIMEZONE
    return datetime.now(zone).date()


TodayDep = Annotated[date, Depends(get_today)]

# ---------- who is asking ----------
#
# The frontend signs users in (Google) and sends the user's id in the X-User header.
# The backend is on the public internet, so it only trusts that header from a caller that
# also knows API_TOKEN (the frontend). Without API_TOKEN set (local runs, tests) the
# token is not checked.

API_TOKEN = os.getenv("API_TOKEN", "")


def check_api_token(authorization: Annotated[str | None, Header()] = None) -> None:
    if API_TOKEN and not secrets.compare_digest(authorization or "", f"Bearer {API_TOKEN}"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or wrong API token",
            headers={"WWW-Authenticate": "Bearer"},
        )


SEEN_EVERY = timedelta(hours=1)  # how often last_seen is refreshed (not on every request)


def get_owner(
    _: Annotated[None, Depends(check_api_token)],
    x_user: Annotated[
        str,
        Header(min_length=1, max_length=255, pattern=r"\S", description="The signed-in user's id"),
    ],
    session: SessionDep,
) -> str:
    """The caller's user id. Their appuser row is made on their first request."""
    owner = x_user.strip()
    now = utcnow()
    user = session.get(AppUser, owner)
    if user is None:
        session.add(AppUser(id=owner, created_at=now, last_seen=now))
        session.commit()
    elif now - aware(user.last_seen) > SEEN_EVERY:
        user.last_seen = now
        session.add(user)
        session.commit()
    return owner


def aware(moment: datetime) -> datetime:
    """SQLite gives back times without a time zone; they are UTC."""
    return moment if moment.tzinfo else moment.replace(tzinfo=utcnow().tzinfo)


OwnerDep = Annotated[str, Depends(get_owner)]


# ---------- helpers ----------


def get_person_or_404(session: Session, person_id: int, owner: str) -> Person:
    """The person, if it exists AND belongs to this user. Someone else's person is a 404,
    so ids of other users' data cannot even be confirmed."""
    person = session.get(Person, person_id)
    if person is None or person.owner != owner:
        raise HTTPException(status_code=404, detail="Person not found")
    return person


def get_gift_or_404(session: Session, gift_id: int, owner: str) -> Gift:
    gift = session.get(Gift, gift_id)
    if gift is None or session.get(Person, gift.person_id).owner != owner:
        raise HTTPException(status_code=404, detail="Gift not found")
    return gift


def merge_and_validate[M: SQLModel](stored: SQLModel, changes: SQLModel, schema: type[M]) -> M:
    """Apply a partial update and re-check the WHOLE record with the create rules.

    This keeps cross-field rules true against stored values (for example, a gift that
    already has a reaction cannot be moved back to 'idea').
    """
    current = stored.model_dump(include=set(schema.model_fields))
    merged = {**current, **changes.model_dump(exclude_unset=True)}
    try:
        return schema.model_validate(merged)
    except ValidationError as exc:
        errors = exc.errors(include_url=False, include_context=False)
        raise RequestValidationError([{**e, "loc": ("body", *e["loc"])} for e in errors]) from exc


def save[T: SQLModel](session: Session, obj: T) -> T:
    session.add(obj)
    session.commit()
    session.refresh(obj)
    return obj


# ---------- health ----------


@app.api_route("/health", methods=["GET", "HEAD"])
def health() -> dict[str, str]:
    """Also answers HEAD (no body): the keep-awake ping uses it, so a large page from the
    host (e.g. while it wakes the server) can never fail the ping as "output too large"."""
    return {"status": "ok"}


# ---------- people ----------


@app.post("/people", response_model=PersonRead, status_code=status.HTTP_201_CREATED)
def create_person(data: PersonCreate, session: SessionDep, owner: OwnerDep) -> Person:
    return save(session, Person.model_validate(data, update={"owner": owner}))


@app.get("/people", response_model=list[PersonRead])
def list_people(
    session: SessionDep,
    owner: OwnerDep,
    q: Annotated[str | None, Query(max_length=100, description="Part of the name")] = None,
    relationship: Relation | None = None,
) -> list[Person]:
    query = select(Person).where(Person.owner == owner)
    if q and q.strip():
        query = query.where(col(Person.name).ilike(f"%{q.strip()}%"))
    if relationship is not None:
        query = query.where(Person.relationship == relationship)
    return list(session.exec(query.order_by(col(Person.name), col(Person.id))).all())


@app.get("/people/upcoming", response_model=list[UpcomingBirthday])
def upcoming_birthdays(
    session: SessionDep,
    owner: OwnerDep,
    today: TodayDep,
    days: Annotated[int, Query(ge=1, le=366)] = 30,
) -> list[UpcomingBirthday]:
    """Birthdays from today through `days` days ahead, soonest first."""
    people = session.exec(
        select(Person).where(Person.owner == owner, col(Person.birthday).is_not(None))
    ).all()
    result = []
    for person in people:
        upcoming = next_birthday(person.birthday, today)
        days_until = (upcoming - today).days
        if days_until <= days:
            result.append(
                UpcomingBirthday(
                    person=PersonRead.model_validate(person),
                    next_birthday=upcoming,
                    days_until=days_until,
                    turning=upcoming.year - person.birthday.year,
                )
            )
    return sorted(result, key=lambda item: (item.days_until, item.person.name))


@app.get("/people/{person_id}", response_model=PersonRead)
def get_person(person_id: IdPath, session: SessionDep, owner: OwnerDep) -> Person:
    return get_person_or_404(session, person_id, owner)


@app.patch("/people/{person_id}", response_model=PersonRead)
def update_person(
    person_id: IdPath, data: PersonUpdate, session: SessionDep, owner: OwnerDep
) -> Person:
    person = get_person_or_404(session, person_id, owner)
    checked = merge_and_validate(person, data, PersonCreate)
    person.sqlmodel_update(checked.model_dump())
    person.updated_at = utcnow()
    return save(session, person)


@app.delete("/people/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(person_id: IdPath, session: SessionDep, owner: OwnerDep) -> Response:
    """Deletes the person and all of their gifts."""
    session.delete(get_person_or_404(session, person_id, owner))
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.put("/me")
def save_profile(data: ProfileUpdate, session: SessionDep, owner: OwnerDep) -> dict[str, str]:
    """The app sends the user's Google email and name after sign-in."""
    user = session.get(AppUser, owner)
    user.email = (data.email or "").strip() or None
    user.name = (data.name or "").strip() or None
    user.last_seen = utcnow()
    save(session, user)
    return {"status": "saved"}


@app.delete("/me")
def delete_my_data(session: SessionDep, owner: OwnerDep) -> dict[str, int]:
    """Deletes everything of the calling user: all their people and all their gifts."""
    people = session.exec(select(Person).where(Person.owner == owner)).all()
    for person in people:
        session.delete(person)  # their gifts go with them
    for table in (PushDevice, LinkCode, SentNotice, AIUsage):  # phones, codes, history, AI use
        for row in session.exec(select(table).where(table.owner == owner)).all():
            session.delete(row)
    session.flush()  # the people go first: they point to the user row
    user = session.get(AppUser, owner)
    if user is not None:
        session.delete(user)
    session.commit()
    return {"deleted_people": len(people)}


# ---------- gifts ----------


@app.post("/people/{person_id}/gifts", response_model=GiftRead, status_code=status.HTTP_201_CREATED)
def create_gift(person_id: IdPath, data: GiftCreate, session: SessionDep, owner: OwnerDep) -> Gift:
    get_person_or_404(session, person_id, owner)
    return save(session, Gift.model_validate(data, update={"person_id": person_id}))


@app.get("/gifts", response_model=list[GiftRead])
def list_all_gifts(session: SessionDep, owner: OwnerDep) -> list[Gift]:
    """Every gift of every person of this user, in one call (the app's start page needs all)."""
    query = (
        select(Gift)
        .join(Person)
        .where(Person.owner == owner)
        .order_by(col(Gift.created_at).desc(), col(Gift.id).desc())
    )
    return list(session.exec(query).all())


@app.get("/home", response_model=HomeData)
def home(
    session: SessionDep,
    owner: OwnerDep,
    today: TodayDep,
    days: Annotated[int, Query(ge=1, le=366)] = 30,
) -> HomeData:
    """People, upcoming birthdays and all gifts in one call: one round trip per page load."""
    return HomeData(
        people=list_people(session, owner),
        upcoming=upcoming_birthdays(session, owner, today, days),
        gifts=list_all_gifts(session, owner),
    )


@app.get("/people/{person_id}/gifts", response_model=list[GiftRead])
def list_gifts(
    person_id: IdPath,
    session: SessionDep,
    owner: OwnerDep,
    status_filter: Annotated[GiftStatus | None, Query(alias="status")] = None,
) -> list[Gift]:
    get_person_or_404(session, person_id, owner)
    query = select(Gift).where(Gift.person_id == person_id)
    if status_filter is not None:
        query = query.where(Gift.status == status_filter)
    query = query.order_by(col(Gift.created_at).desc(), col(Gift.id).desc())
    return list(session.exec(query).all())


@app.get("/gifts/{gift_id}", response_model=GiftRead)
def get_gift(gift_id: IdPath, session: SessionDep, owner: OwnerDep) -> Gift:
    return get_gift_or_404(session, gift_id, owner)


@app.patch("/gifts/{gift_id}", response_model=GiftRead)
def update_gift(gift_id: IdPath, data: GiftUpdate, session: SessionDep, owner: OwnerDep) -> Gift:
    gift = get_gift_or_404(session, gift_id, owner)
    checked = merge_and_validate(gift, data, GiftCreate)
    gift.sqlmodel_update(checked.model_dump())
    gift.updated_at = utcnow()
    return save(session, gift)


@app.delete("/gifts/{gift_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_gift(gift_id: IdPath, session: SessionDep, owner: OwnerDep) -> Response:
    session.delete(get_gift_or_404(session, gift_id, owner))
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------- phone notifications (Web Push) ----------
#
# 1. The app (signed in) asks POST /notifications/link for a short code.
# 2. The landing page's notify page asks the phone for permission, then sends the code and
#    the phone's push address to POST /notifications/devices (no sign-in on that page).
# 3. Once a day cron-job.org calls POST /notifications/run, which works out what to send
#    (notifications.py) and pushes it to every phone of every user.

VAPID_PUBLIC_KEY = os.getenv("VAPID_PUBLIC_KEY", "")
VAPID_PRIVATE_KEY = os.getenv("VAPID_PRIVATE_KEY", "")
VAPID_SUBJECT = os.getenv("VAPID_SUBJECT", "mailto:giftwise@example.com")
CRON_TOKEN = os.getenv("CRON_TOKEN", "")
ISRAEL = ZoneInfo("Asia/Jerusalem")
CODE_LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # no 0/O or 1/I: easy to type on a phone
CODE_LIFETIME = timedelta(minutes=15)

# Gifts that count for "tomorrow": the most advanced one wins.
STATUS_ORDER = {"given": 4, "purchased": 3, "planned": 2, "idea": 1}


class PushGone(Exception):
    """The push service says this phone unsubscribed: forget it."""


def send_web_push(device: PushDevice, notice: Notice) -> None:
    """Encrypt and send one notification. Replaced by a fake in tests."""
    from pywebpush import WebPushException, webpush

    try:
        webpush(
            subscription_info={
                "endpoint": device.endpoint,
                "keys": {"p256dh": device.p256dh, "auth": device.auth},
            },
            data=json.dumps({"title": notice.title, "body": notice.body, "url": notice.url}),
            vapid_private_key=VAPID_PRIVATE_KEY,
            vapid_claims={"sub": VAPID_SUBJECT},
            ttl=12 * 3600,
        )
    except WebPushException as exc:
        if exc.response is not None and exc.response.status_code in (404, 410):
            raise PushGone from exc
        raise


def get_sender() -> Callable[[PushDevice, Notice], None]:
    return send_web_push


SenderDep = Annotated[Callable[[PushDevice, Notice], None], Depends(get_sender)]


def israel_today() -> date:
    return datetime.now(ISRAEL).date()


IsraelTodayDep = Annotated[date, Depends(israel_today)]


def check_cron_token(authorization: Annotated[str | None, Header()] = None) -> None:
    """Only cron-job.org (which knows CRON_TOKEN) may start a run."""
    if not CRON_TOKEN or not secrets.compare_digest(authorization or "", f"Bearer {CRON_TOKEN}"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Wrong cron token")


@app.get("/notifications/public-key")
def notifications_public_key() -> dict[str, str]:
    """The VAPID public key the notify page subscribes with (public by design)."""
    if not VAPID_PUBLIC_KEY:
        raise HTTPException(status_code=503, detail="Notifications are not set up")
    return {"key": VAPID_PUBLIC_KEY}


@app.get("/notifications", response_model=NotificationStatus)
def notification_status(session: SessionDep, owner: OwnerDep) -> NotificationStatus:
    devices = session.exec(select(PushDevice).where(PushDevice.owner == owner)).all()
    return NotificationStatus(devices=len(devices))


@app.post("/notifications/link")
def notification_link(session: SessionDep, owner: OwnerDep) -> dict[str, str | int]:
    """A fresh code for this user, good for 15 minutes (and for several phones)."""
    now = utcnow()
    for old in session.exec(select(LinkCode).where(col(LinkCode.expires_at) < now)).all():
        session.delete(old)
    code = "".join(secrets.choice(CODE_LETTERS) for _ in range(6))
    session.add(LinkCode(code=code, owner=owner, expires_at=now + CODE_LIFETIME))
    session.commit()
    return {"code": code, "expires_in": int(CODE_LIFETIME.total_seconds())}


@app.post("/notifications/devices", status_code=status.HTTP_201_CREATED)
def add_device(data: DeviceCreate, session: SessionDep) -> dict[str, str]:
    """Called by the notify page with the code from the app. No sign-in: the code is the proof."""
    link = session.get(LinkCode, data.code.strip().upper())
    if link is None or aware(link.expires_at) < utcnow():
        raise HTTPException(
            status_code=404, detail="This code is wrong or expired. Get a new one in the app."
        )
    sub = data.subscription
    device = session.exec(select(PushDevice).where(PushDevice.endpoint == sub.endpoint)).first()
    if device is None:
        device = PushDevice(endpoint=sub.endpoint, owner=link.owner, p256dh="", auth="")
    device.owner, device.p256dh, device.auth = link.owner, sub.keys.p256dh, sub.keys.auth
    save(session, device)
    return {"status": "on"}


@app.delete("/notifications/devices")
def remove_devices(session: SessionDep, owner: OwnerDep) -> dict[str, int]:
    """Turn notifications off on every phone of this user."""
    devices = session.exec(select(PushDevice).where(PushDevice.owner == owner)).all()
    for device in devices:
        session.delete(device)
    session.commit()
    return {"removed": len(devices)}


def someone(person: Person) -> Someone:
    best = max(person.gifts, key=lambda g: STATUS_ORDER.get(g.status, 0), default=None)
    return Someone(
        id=person.id,
        name=person.name,
        birthday=person.birthday,
        gift_title=best.title if best else None,
        gift_status=best.status if best else None,
    )


@app.post("/notifications/run", dependencies=[Depends(check_cron_token)])
def run_notifications(session: SessionDep, today: IsraelTodayDep, send: SenderDep) -> dict:
    """Send today's notifications to every user with a phone. Safe to call twice a day."""
    sent = failed = removed = 0
    owners = sorted(set(session.exec(select(PushDevice.owner)).all()))
    for owner in owners:
        people = session.exec(
            select(Person).where(Person.owner == owner, col(Person.birthday).is_not(None))
        ).all()
        already = set(session.exec(select(SentNotice.key).where(SentNotice.owner == owner)).all())
        notices = [
            n for n in notices_for([someone(p) for p in people], today) if n.key not in already
        ]
        if not notices:
            continue
        devices = session.exec(select(PushDevice).where(PushDevice.owner == owner)).all()
        for notice in notices:
            delivered = False
            for device in devices:
                if device.id is None:  # removed earlier in this run
                    continue
                try:
                    send(device, notice)
                    delivered = True
                    sent += 1
                except PushGone:
                    session.delete(device)
                    session.flush()
                    device.id = None
                    removed += 1
                except Exception:  # one bad phone must not stop the others
                    failed += 1
            if delivered:
                session.add(SentNotice(owner=owner, key=notice.key))
        session.commit()
    return {
        "day": today.isoformat(),
        "users": len(owners),
        "sent": sent,
        "failed": failed,
        "removed": removed,
    }


# ---------- AI gift ideas (the ai-service proposes; nothing is saved here) ----------

AI_DAILY_LIMIT = int(os.getenv("AI_DAILY_LIMIT", "10"))


@app.post("/people/{person_id}/suggestions", response_model=list[GiftIdea])
def suggest_gifts(
    person_id: IdPath,
    session: SessionDep,
    owner: OwnerDep,
    today: TodayDep,
    ai: AIClientDep,
    data: SuggestionsRequest | None = None,
) -> list[GiftIdea]:
    """Gift ideas for one person. Saving one is an ordinary POST .../gifts with source "ai"."""
    person = get_person_or_404(session, person_id, owner)
    usage = session.exec(
        select(AIUsage).where(AIUsage.owner == owner, AIUsage.day == today)
    ).first() or AIUsage(owner=owner, day=today)
    if usage.runs >= AI_DAILY_LIMIT:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"You used today's {AI_DAILY_LIMIT} AI suggestions. More tomorrow.",
        )
    profile = profile_for(person, today, (data or SuggestionsRequest()).count)
    session.commit()  # never hold a transaction open across a slow network call
    try:
        ideas = ai.suggest(profile)
    except AIServiceUnavailable as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The AI helper is not available right now. Everything else works.",
        ) from exc
    except AIServiceBadOutput as exc:
        usage.runs += 1  # the model ran (and may have cost something)
        save(session, usage)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The AI helper gave an answer we could not use. Try again.",
        ) from exc
    usage.runs += 1
    save(session, usage)
    return ideas
