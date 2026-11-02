"""GiftWise backend: people, their gifts, and upcoming birthdays."""

from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Path, Query, Response, status
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from sqlmodel import Session, SQLModel, col, select

from .birthdays import next_birthday
from .db import get_session, init_db
from .models import (
    Gift,
    GiftCreate,
    GiftRead,
    GiftStatus,
    GiftUpdate,
    Person,
    PersonCreate,
    PersonRead,
    PersonUpdate,
    Relation,
    UpcomingBirthday,
    utcnow,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # create tables if they do not exist yet
    yield


app = FastAPI(title="GiftWise API", version="0.1.0", lifespan=lifespan)

SessionDep = Annotated[Session, Depends(get_session)]
# SQLite stores ids as signed 64-bit integers; larger numbers would crash the query.
IdPath = Annotated[int, Path(ge=1, le=2**63 - 1)]


def get_today() -> date:
    """Today's date. A dependency, so tests can pin it to a fixed day."""
    return date.today()


TodayDep = Annotated[date, Depends(get_today)]


# ---------- helpers ----------


def get_person_or_404(session: Session, person_id: int) -> Person:
    person = session.get(Person, person_id)
    if person is None:
        raise HTTPException(status_code=404, detail="Person not found")
    return person


def get_gift_or_404(session: Session, gift_id: int) -> Gift:
    gift = session.get(Gift, gift_id)
    if gift is None:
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


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# ---------- people ----------


@app.post("/people", response_model=PersonRead, status_code=status.HTTP_201_CREATED)
def create_person(data: PersonCreate, session: SessionDep) -> Person:
    return save(session, Person.model_validate(data))


@app.get("/people", response_model=list[PersonRead])
def list_people(
    session: SessionDep,
    q: Annotated[str | None, Query(max_length=100, description="Part of the name")] = None,
    relationship: Relation | None = None,
) -> list[Person]:
    query = select(Person)
    if q and q.strip():
        query = query.where(col(Person.name).ilike(f"%{q.strip()}%"))
    if relationship is not None:
        query = query.where(Person.relationship == relationship)
    return list(session.exec(query.order_by(col(Person.name), col(Person.id))).all())


@app.get("/people/upcoming", response_model=list[UpcomingBirthday])
def upcoming_birthdays(
    session: SessionDep,
    today: TodayDep,
    days: Annotated[int, Query(ge=1, le=366)] = 30,
) -> list[UpcomingBirthday]:
    """Birthdays from today through `days` days ahead, soonest first."""
    people = session.exec(select(Person).where(col(Person.birthday).is_not(None))).all()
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
def get_person(person_id: IdPath, session: SessionDep) -> Person:
    return get_person_or_404(session, person_id)


@app.patch("/people/{person_id}", response_model=PersonRead)
def update_person(person_id: IdPath, data: PersonUpdate, session: SessionDep) -> Person:
    person = get_person_or_404(session, person_id)
    checked = merge_and_validate(person, data, PersonCreate)
    person.sqlmodel_update(checked.model_dump())
    person.updated_at = utcnow()
    return save(session, person)


@app.delete("/people/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(person_id: IdPath, session: SessionDep) -> Response:
    """Deletes the person and all of their gifts."""
    session.delete(get_person_or_404(session, person_id))
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------- gifts ----------


@app.post("/people/{person_id}/gifts", response_model=GiftRead, status_code=status.HTTP_201_CREATED)
def create_gift(person_id: IdPath, data: GiftCreate, session: SessionDep) -> Gift:
    get_person_or_404(session, person_id)
    return save(session, Gift.model_validate(data, update={"person_id": person_id}))


@app.get("/people/{person_id}/gifts", response_model=list[GiftRead])
def list_gifts(
    person_id: IdPath,
    session: SessionDep,
    status_filter: Annotated[GiftStatus | None, Query(alias="status")] = None,
) -> list[Gift]:
    get_person_or_404(session, person_id)
    query = select(Gift).where(Gift.person_id == person_id)
    if status_filter is not None:
        query = query.where(Gift.status == status_filter)
    query = query.order_by(col(Gift.created_at).desc(), col(Gift.id).desc())
    return list(session.exec(query).all())


@app.get("/gifts/{gift_id}", response_model=GiftRead)
def get_gift(gift_id: IdPath, session: SessionDep) -> Gift:
    return get_gift_or_404(session, gift_id)


@app.patch("/gifts/{gift_id}", response_model=GiftRead)
def update_gift(gift_id: IdPath, data: GiftUpdate, session: SessionDep) -> Gift:
    gift = get_gift_or_404(session, gift_id)
    checked = merge_and_validate(gift, data, GiftCreate)
    gift.sqlmodel_update(checked.model_dump())
    gift.updated_at = utcnow()
    return save(session, gift)


@app.delete("/gifts/{gift_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_gift(gift_id: IdPath, session: SessionDep) -> Response:
    session.delete(get_gift_or_404(session, gift_id))
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
