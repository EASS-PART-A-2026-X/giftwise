"""Shared test setup: every test gets its own fresh database and a fixed 'today'.

By default each test gets a new SQLite file. With TEST_DATABASE_URL set to an empty
PostgreSQL database, every test runs there instead (tables are dropped before each one).
"""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel

import app.main as app_main
from app.db import drop_views, get_session, init_db, make_engine
from app.main import app, get_today

TODAY = date(2026, 11, 1)  # every test sees the same day, so results never drift


@contextmanager
def client_for(db_url: str, today: date = TODAY) -> Iterator[TestClient]:
    """A TestClient wired to the given database file, as if the app had just started."""
    engine = make_engine(db_url)
    init_db(engine)

    def override_get_session() -> Iterator[Session]:
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_today] = lambda: today
    # The app's startup step creates tables; point it at the test database, not backend/data.
    real_init_db = app_main.init_db
    app_main.init_db = lambda: init_db(engine)
    try:
        with TestClient(app, headers={"X-User": "user-a"}) as test_client:
            yield test_client
    finally:
        app_main.init_db = real_init_db
        app.dependency_overrides.clear()
        engine.dispose()


@pytest.fixture
def db_url(tmp_path) -> str:
    postgres = os.getenv("TEST_DATABASE_URL")
    if not postgres:
        return f"sqlite:///{tmp_path / 'test.db'}"
    engine = make_engine(postgres)
    drop_views(engine)  # views use the tables, so they go first
    SQLModel.metadata.drop_all(engine)  # start every test from an empty database
    engine.dispose()
    return postgres


@pytest.fixture
def client(db_url) -> Iterator[TestClient]:
    with client_for(db_url) as test_client:
        yield test_client


@pytest.fixture
def make_person(client):
    """Create a person through the API and return its JSON."""

    def _make(**overrides) -> dict:
        payload = {"name": "Noa", "relationship": "friend", **overrides}
        response = client.post("/people", json=payload)
        assert response.status_code == 201, response.text
        return response.json()

    return _make


@pytest.fixture
def make_gift(client, make_person):
    """Create a gift (and, unless given, a person for it) and return its JSON."""

    def _make(person_id: int | None = None, **overrides) -> dict:
        if person_id is None:
            person_id = make_person()["id"]
        payload = {"title": "Yoga mat", **overrides}
        response = client.post(f"/people/{person_id}/gifts", json=payload)
        assert response.status_code == 201, response.text
        return response.json()

    return _make
