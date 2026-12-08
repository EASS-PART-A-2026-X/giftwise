"""People: create, read, list, update, delete, validation."""

import pytest


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# ---------- create ----------


def test_create_person(client):
    payload = {
        "name": "Noa Levi",
        "relationship": "friend",
        "birthday": "1998-11-13",
        "interests": ["yoga", "coffee"],
        "dislikes": ["kitchen gadgets"],
        "default_budget": 200,
        "notes": "Prefers experiences over things",
    }
    response = client.post("/people", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    for key, value in payload.items():
        assert body[key] == value
    assert body["created_at"] and body["updated_at"]


def test_create_uses_defaults(make_person):
    body = make_person()
    assert body["birthday"] is None
    assert body["interests"] == []
    assert body["dislikes"] == []
    assert body["default_budget"] is None


def test_create_trims_name_and_cleans_tags(make_person):
    body = make_person(name="  Omer  ", interests=[" yoga ", "Yoga", "coffee"])
    assert body["name"] == "Omer"
    assert body["interests"] == ["yoga", "coffee"]  # trimmed, duplicate dropped


@pytest.mark.parametrize(
    "payload",
    [
        {"relationship": "friend"},  # missing name
        {"name": "Noa"},  # missing relationship
        {"name": "   ", "relationship": "friend"},  # blank name
        {"name": "N" * 101, "relationship": "friend"},  # name too long
        {"name": "Noa", "relationship": "neighbor"},  # unknown relationship
        {"name": "Noa", "relationship": "friend", "birthday": "2999-01-01"},  # future
        {"name": "Noa", "relationship": "friend", "birthday": "13/11/1998"},  # bad format
        {"name": "Noa", "relationship": "friend", "interests": [""]},  # empty tag
        {"name": "Noa", "relationship": "friend", "interests": ["x" * 41]},  # tag too long
        {"name": "Noa", "relationship": "friend", "interests": [f"t{i}" for i in range(21)]},
        {"name": "Noa", "relationship": "friend", "default_budget": -1},
        {"name": "Noa", "relationship": "friend", "default_budget": 100_001},
        {"name": "Noa", "relationship": "friend", "notes": "x" * 2001},
        {"name": "Noa", "relationship": "friend", "id": 7},  # unknown field
    ],
)
def test_create_rejects_invalid_input(client, payload):
    assert client.post("/people", json=payload).status_code == 422
    assert client.get("/people").json() == []  # nothing was saved


# ---------- read and list ----------


def test_get_person(client, make_person):
    created = make_person()
    response = client.get(f"/people/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_list_empty(client):
    response = client.get("/people")
    assert response.status_code == 200
    assert response.json() == []


def test_list_is_sorted_by_name(client, make_person):
    for name in ["Yael", "Avi", "Moran"]:
        make_person(name=name)
    assert [p["name"] for p in client.get("/people").json()] == ["Avi", "Moran", "Yael"]


def test_search_by_name_is_case_insensitive(client, make_person):
    make_person(name="Daniel")
    make_person(name="Dana")
    make_person(name="Omer")
    names = [p["name"] for p in client.get("/people", params={"q": "DAN"}).json()]
    assert names == ["Dana", "Daniel"]


def test_filter_by_relationship(client, make_person):
    make_person(name="Mom", relationship="family")
    make_person(name="Noa", relationship="friend")
    names = [p["name"] for p in client.get("/people", params={"relationship": "family"}).json()]
    assert names == ["Mom"]


def test_filter_by_unknown_relationship_is_422(client):
    assert client.get("/people", params={"relationship": "neighbor"}).status_code == 422


# ---------- update ----------


def test_partial_update_changes_only_sent_fields(client, make_person):
    created = make_person(interests=["yoga"], notes="keep me")
    response = client.patch(f"/people/{created['id']}", json={"default_budget": 300})

    assert response.status_code == 200
    body = response.json()
    assert body["default_budget"] == 300
    assert body["interests"] == ["yoga"]
    assert body["notes"] == "keep me"
    assert body["created_at"] == created["created_at"]
    assert body["updated_at"] > created["updated_at"]


def test_update_can_clear_optional_field(client, make_person):
    created = make_person(birthday="1998-11-13")
    response = client.patch(f"/people/{created['id']}", json={"birthday": None})
    assert response.status_code == 200
    assert response.json()["birthday"] is None


@pytest.mark.parametrize(
    "payload",
    [
        {"name": None},
        {"name": "  "},
        {"relationship": "neighbor"},
        {"relationship": None},
        {"birthday": "2999-01-01"},
        {"interests": None},
        {"default_budget": -5},
        {"created_at": "2000-01-01T00:00:00"},  # unknown / server-owned field
    ],
)
def test_update_rejects_invalid_input(client, make_person, payload):
    created = make_person()
    response = client.patch(f"/people/{created['id']}", json=payload)
    assert response.status_code == 422
    assert client.get(f"/people/{created['id']}").json() == created  # unchanged


# ---------- delete ----------


def test_delete_person(client, make_person):
    created = make_person()
    assert client.delete(f"/people/{created['id']}").status_code == 204
    assert client.get(f"/people/{created['id']}").status_code == 404


# ---------- not found ----------


@pytest.mark.parametrize(
    ("method", "kwargs"),
    [("get", {}), ("patch", {"json": {"notes": "x"}}), ("delete", {})],
)
def test_missing_person_returns_404(client, method, kwargs):
    response = getattr(client, method)("/people/9999", **kwargs)
    assert response.status_code == 404
    assert response.json() == {"detail": "Person not found"}


@pytest.mark.parametrize("bad_id", ["0", "-1", "abc", str(2**63)])
def test_invalid_id_is_422(client, bad_id):
    assert client.get(f"/people/{bad_id}").status_code == 422


def test_health_answers_head_without_a_body(client):
    response = client.head("/health")
    assert response.status_code == 200
    assert response.content == b""
