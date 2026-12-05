"""The appuser table: one row per user, their Google email and name, and two console views."""

from sqlalchemy import text
from sqlmodel import Session

from app.db import make_engine
from app.models import AppUser


def rows(db_url, query):
    engine = make_engine(db_url)
    try:
        with engine.connect() as conn:
            return [dict(r._mapping) for r in conn.execute(text(query))]
    finally:
        engine.dispose()


def test_first_request_makes_the_user_row(client, db_url):
    client.get("/people")
    users = rows(db_url, "SELECT id, email FROM appuser")
    assert users == [{"id": "user-a", "email": None}]


def test_profile_saves_email_and_name(client, db_url):
    response = client.put("/me", json={"email": " noa@example.com ", "name": "Noa Levi"})
    assert response.status_code == 200
    client.put("/me", json={"email": "noa@example.com", "name": "Noa Levi"})  # again: same row
    assert rows(db_url, "SELECT id, email, name FROM appuser") == [
        {"id": "user-a", "email": "noa@example.com", "name": "Noa Levi"}
    ]


def test_profile_is_validated(client):
    assert client.put("/me", json={"email": "x" * 400}).status_code == 422


def test_views_show_each_users_people(client, db_url, make_person):
    client.put("/me", json={"email": "a@example.com", "name": "A"})
    make_person(name="Noa", birthday="1990-12-06")
    make_person(name="Dan")  # no birthday
    client.post(
        "/people", json={"name": "Avi", "relationship": "friend"}, headers={"X-User": "user-b"}
    )
    overview = {r["user_id"]: r for r in rows(db_url, "SELECT * FROM users_overview")}
    assert (overview["user-a"]["people"], overview["user-a"]["birthdays"]) == (2, 1)
    assert overview["user-a"]["email"] == "a@example.com"
    assert overview["user-b"]["people"] == 1
    mine = rows(db_url, "SELECT person FROM user_birthdays WHERE user_email = 'a@example.com'")
    assert sorted(r["person"] for r in mine) == ["Dan", "Noa"]


def test_delete_my_data_removes_the_user_row(client, db_url, make_person):
    client.put("/me", json={"email": "a@example.com", "name": "A"})
    make_person()
    assert client.delete("/me").status_code == 200
    engine = make_engine(db_url)
    with Session(engine) as session:
        assert session.get(AppUser, "user-a") is None
    engine.dispose()
