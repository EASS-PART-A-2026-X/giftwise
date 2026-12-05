import os

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

PROFILE = {
    "relationship": "friend",
    "age": 30,
    "interests": ["yoga", "coffee"],
    "dislikes": ["books"],
    "budget": 200,
    "past_gifts": [{"title": "Yoga mat", "status": "given", "reaction": "loved"}],
    "count": 3,
}


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture
def profile():
    return {**PROFILE}
