"""Gifts: nested under a person, status flow, reaction rule, cascade delete."""

import pytest


def test_create_gift(client, make_person):
    person = make_person()
    payload = {
        "title": "Yoga mat",
        "description": "Cork, 5 mm",
        "occasion": "birthday",
        "occasion_date": "2026-11-13",
        "price": 150,
        "status": "planned",
        "url": "https://example.com/mat",
    }
    response = client.post(f"/people/{person['id']}/gifts", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["person_id"] == person["id"]
    for key, value in payload.items():
        assert body[key] == value


def test_create_gift_defaults(make_gift):
    body = make_gift()
    assert body["occasion"] == "birthday"
    assert body["status"] == "idea"
    assert body["source"] == "manual"
    assert body["reaction"] is None


def test_create_gift_for_missing_person_is_404(client):
    response = client.post("/people/9999/gifts", json={"title": "Book"})
    assert response.status_code == 404
    assert response.json() == {"detail": "Person not found"}


@pytest.mark.parametrize(
    "payload",
    [
        {},  # missing title
        {"title": "  "},
        {"title": "x" * 121},
        {"title": "Book", "price": -1},
        {"title": "Book", "price": 100_001},
        {"title": "Book", "occasion": "graduation"},
        {"title": "Book", "status": "lost"},
        {"title": "Book", "source": "magic"},
        {"title": "Book", "url": "not-a-url"},
        {"title": "Book", "url": "ftp://example.com/book"},
        {"title": "Book", "reaction": "loved"},  # reaction needs status 'given'
        {"title": "Book", "status": "given", "reaction": "wow"},
        {"title": "Book", "person_id": 5},  # person comes from the path only
    ],
)
def test_create_gift_rejects_invalid_input(client, make_person, payload):
    person = make_person()
    response = client.post(f"/people/{person['id']}/gifts", json=payload)
    assert response.status_code == 422
    assert client.get(f"/people/{person['id']}/gifts").json() == []


def test_given_gift_may_have_a_reaction(make_gift):
    body = make_gift(status="given", reaction="loved")
    assert body["reaction"] == "loved"


def test_list_gifts_of_one_person_newest_first(client, make_person, make_gift):
    noa = make_person(name="Noa")
    omer = make_person(name="Omer")
    first = make_gift(noa["id"], title="Book")
    second = make_gift(noa["id"], title="Mug")
    make_gift(omer["id"], title="Not Noa's")

    titles = [g["title"] for g in client.get(f"/people/{noa['id']}/gifts").json()]
    assert titles == [second["title"], first["title"]]


def test_filter_gifts_by_status(client, make_person, make_gift):
    person = make_person()
    make_gift(person["id"], title="Idea one")
    make_gift(person["id"], title="Bought", status="purchased")

    response = client.get(f"/people/{person['id']}/gifts", params={"status": "purchased"})
    assert [g["title"] for g in response.json()] == ["Bought"]


def test_list_gifts_of_missing_person_is_404(client):
    assert client.get("/people/9999/gifts").status_code == 404


def test_get_gift(client, make_gift):
    created = make_gift()
    response = client.get(f"/gifts/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_status_flow_to_given_with_reaction(client, make_gift):
    gift = make_gift()
    for step in ["planned", "purchased"]:
        assert client.patch(f"/gifts/{gift['id']}", json={"status": step}).status_code == 200

    response = client.patch(f"/gifts/{gift['id']}", json={"status": "given", "reaction": "liked"})
    assert response.status_code == 200
    assert response.json()["status"] == "given"
    assert response.json()["reaction"] == "liked"


def test_update_rechecks_rule_against_stored_values(client, make_gift):
    """A stored reaction blocks moving the gift back to 'idea' (cross-field rule)."""
    gift = make_gift(status="given", reaction="loved")
    response = client.patch(f"/gifts/{gift['id']}", json={"status": "idea"})
    assert response.status_code == 422

    # clearing the reaction in the same request is allowed
    response = client.patch(f"/gifts/{gift['id']}", json={"status": "idea", "reaction": None})
    assert response.status_code == 200


@pytest.mark.parametrize(
    "payload",
    [{"title": None}, {"title": ""}, {"price": -3}, {"status": "lost"}, {"url": "nope"}],
)
def test_update_gift_rejects_invalid_input(client, make_gift, payload):
    gift = make_gift()
    assert client.patch(f"/gifts/{gift['id']}", json=payload).status_code == 422
    assert client.get(f"/gifts/{gift['id']}").json() == gift


def test_delete_gift(client, make_gift):
    gift = make_gift()
    assert client.delete(f"/gifts/{gift['id']}").status_code == 204
    assert client.get(f"/gifts/{gift['id']}").status_code == 404


@pytest.mark.parametrize(
    ("method", "kwargs"),
    [("get", {}), ("patch", {"json": {"status": "planned"}}), ("delete", {})],
)
def test_missing_gift_returns_404(client, method, kwargs):
    response = getattr(client, method)("/gifts/9999", **kwargs)
    assert response.status_code == 404
    assert response.json() == {"detail": "Gift not found"}


def test_deleting_a_person_deletes_their_gifts(client, make_person, make_gift):
    noa = make_person(name="Noa")
    omer = make_person(name="Omer")
    noa_gift = make_gift(noa["id"])
    omer_gift = make_gift(omer["id"])

    assert client.delete(f"/people/{noa['id']}").status_code == 204
    assert client.get(f"/gifts/{noa_gift['id']}").status_code == 404
    assert client.get(f"/gifts/{omer_gift['id']}").status_code == 200  # others untouched


def test_all_gifts_in_one_call_only_mine(client, make_person, make_gift):
    noa, dan = make_person(name="Noa")["id"], make_person(name="Dan")["id"]
    make_gift(noa, title="Mat")
    make_gift(dan, title="Book")
    other = client.post(
        "/people", json={"name": "Avi", "relationship": "friend"}, headers={"X-User": "user-b"}
    ).json()["id"]
    client.post(f"/people/{other}/gifts", json={"title": "Secret"}, headers={"X-User": "user-b"})
    response = client.get("/gifts")
    assert response.status_code == 200
    assert sorted(g["title"] for g in response.json()) == ["Book", "Mat"]
    assert {g["person_id"] for g in response.json()} == {noa, dan}


def test_home_is_people_upcoming_and_gifts_in_one_call(client, make_person, make_gift):
    noa = make_person(name="Noa", birthday="1990-11-05")  # today in tests is 2026-11-01
    make_person(name="Dan", birthday="1990-06-01")
    make_gift(noa["id"], title="Mat")
    client.post(
        "/people", json={"name": "Avi", "relationship": "friend"}, headers={"X-User": "user-b"}
    )
    home = client.get("/home", params={"days": 30}).json()
    assert [p["name"] for p in home["people"]] == ["Dan", "Noa"]
    assert [u["person"]["name"] for u in home["upcoming"]] == ["Noa"]
    assert home["upcoming"][0]["days_until"] == 4
    assert [g["title"] for g in home["gifts"]] == ["Mat"]
    assert home["people"] == client.get("/people").json()  # the same as the single calls
    assert home["upcoming"] == client.get("/people/upcoming", params={"days": 30}).json()
    assert home["gifts"] == client.get("/gifts").json()
