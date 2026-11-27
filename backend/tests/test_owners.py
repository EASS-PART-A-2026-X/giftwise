"""Each signed-in user sees only their own people and gifts (the X-User header).

The test client sends X-User: user-a. B is another user: everything of A's is a 404 to B,
as if it did not exist.
"""

import sqlite3

import pytest
from sqlmodel import Session, select

import app.main as app_main
from app.db import init_db, make_engine
from app.models import Person
from tests.conftest import client_for

B = {"X-User": "user-b"}


def test_people_list_is_per_user(client, make_person):
    make_person(name="Noa")
    client.post("/people", json={"name": "Avi", "relationship": "family"}, headers=B)
    assert [p["name"] for p in client.get("/people").json()] == ["Noa"]
    assert [p["name"] for p in client.get("/people", headers=B).json()] == ["Avi"]


def test_upcoming_is_per_user(client, make_person):
    make_person(name="Noa", birthday="1998-11-05")  # tests run on 2026-11-01
    assert len(client.get("/people/upcoming").json()) == 1
    assert client.get("/people/upcoming", headers=B).json() == []


def test_someone_elses_person_is_not_found(client, make_person):
    pid = make_person()["id"]
    assert client.get(f"/people/{pid}", headers=B).status_code == 404
    assert client.patch(f"/people/{pid}", json={"name": "X"}, headers=B).status_code == 404
    assert client.delete(f"/people/{pid}", headers=B).status_code == 404
    assert client.get(f"/people/{pid}/gifts", headers=B).status_code == 404
    gift = {"title": "Sneaky"}
    assert client.post(f"/people/{pid}/gifts", json=gift, headers=B).status_code == 404
    assert client.get(f"/people/{pid}").json()["name"] == "Noa"  # A's data is untouched


def test_someone_elses_gift_is_not_found(client, make_gift):
    gid = make_gift()["id"]
    assert client.get(f"/gifts/{gid}", headers=B).status_code == 404
    assert client.patch(f"/gifts/{gid}", json={"title": "X"}, headers=B).status_code == 404
    assert client.delete(f"/gifts/{gid}", headers=B).status_code == 404
    assert client.get(f"/gifts/{gid}").json()["title"] == "Yoga mat"


def test_owner_is_never_in_the_response(make_person):
    assert "owner" not in make_person()


def test_owner_comes_from_the_header_not_the_body(client):
    body = {"name": "Noa", "relationship": "friend", "owner": "user-b"}
    assert client.post("/people", json=body).status_code == 422  # unknown field


@pytest.mark.parametrize("value", [None, "", "   "])
def test_user_header_is_required(client, value):
    headers = {"X-User": value} if value is not None else {}
    client.headers.pop("X-User")
    assert client.get("/people", headers=headers).status_code == 422


def test_health_needs_no_user(client):
    client.headers.pop("X-User")
    assert client.get("/health").status_code == 200


def test_api_token_is_checked_when_set(client, monkeypatch):
    monkeypatch.setattr(app_main, "API_TOKEN", "s3cret")
    assert client.get("/people").status_code == 401
    wrong = {"Authorization": "Bearer nope"}
    assert client.get("/people", headers=wrong).status_code == 401
    right = {"Authorization": "Bearer s3cret"}
    assert client.get("/people", headers=right).status_code == 200
    assert client.get("/health").status_code == 200  # health stays open for Render


def test_old_database_gets_the_owner_column(tmp_path):
    """A database from before sign-in: its people belong to nobody after the upgrade."""
    path = tmp_path / "old.db"
    db = sqlite3.connect(path)
    db.execute(
        "CREATE TABLE person (id INTEGER PRIMARY KEY, name VARCHAR NOT NULL, "
        "relationship VARCHAR NOT NULL, birthday DATE, interests JSON NOT NULL, "
        "dislikes JSON NOT NULL, default_budget INTEGER, notes VARCHAR, "
        "created_at DATETIME NOT NULL, updated_at DATETIME NOT NULL)"
    )
    db.execute(
        "INSERT INTO person VALUES (1, 'Old', 'friend', NULL, '[]', '[]', NULL, NULL, "
        "'2026-01-01 00:00:00', '2026-01-01 00:00:00')"
    )
    db.commit()
    db.close()

    engine = make_engine(f"sqlite:///{path}")
    init_db(engine)
    with Session(engine) as session:
        assert session.exec(select(Person)).one().owner == ""
    engine.dispose()

    with client_for(f"sqlite:///{path}") as client:
        assert client.get("/people").json() == []  # nobody sees the old, ownerless rows


def test_delete_my_data_removes_only_my_people_and_gifts(client, make_gift):
    mine = make_gift()  # a person of A's with a gift
    make_gift(title="Second")  # another person of A's
    theirs = client.post("/people", json={"name": "Avi", "relationship": "family"}, headers=B)
    their_gift = client.post(
        f"/people/{theirs.json()['id']}/gifts", json={"title": "Book"}, headers=B
    ).json()

    response = client.delete("/me")
    assert response.status_code == 200
    assert response.json() == {"deleted_people": 2}
    assert client.get("/people").json() == []
    assert client.get(f"/gifts/{mine['id']}").status_code == 404  # gifts went too

    assert [p["name"] for p in client.get("/people", headers=B).json()] == ["Avi"]
    assert client.get(f"/gifts/{their_gift['id']}", headers=B).status_code == 200


def test_delete_my_data_twice_is_fine(client):
    assert client.delete("/me").json() == {"deleted_people": 0}


def test_delete_my_data_needs_a_user(client):
    assert client.delete("/me", headers={"X-User": ""}).status_code == 422
