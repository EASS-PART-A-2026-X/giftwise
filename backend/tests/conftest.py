"""Shared test setup: every test gets its own fresh SQLite file and a fixed 'today'."""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

import app.main as app_main
from app.db import get_session, init_db, make_engine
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
    return f"sqlite:///{tmp_path / 'test.db'}"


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
