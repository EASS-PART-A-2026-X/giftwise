"""Data written by one run of the app is still there after a restart."""

from tests.conftest import client_for


def test_data_survives_restart(db_url):
    with client_for(db_url) as first_run:
        person = first_run.post(
            "/people", json={"name": "Persisted", "relationship": "family"}
        ).json()
        gift = first_run.post(f"/people/{person['id']}/gifts", json={"title": "Scarf"}).json()

    # A brand-new app instance on the same database file.
    with client_for(db_url) as second_run:
        assert second_run.get(f"/people/{person['id']}").json()["name"] == "Persisted"
        assert second_run.get(f"/gifts/{gift['id']}").json()["title"] == "Scarf"


def test_database_file_is_created_automatically(tmp_path):
    db_file = tmp_path / "nested" / "folder" / "app.db"
    with client_for(f"sqlite:///{db_file}") as client:
        assert client.get("/health").status_code == 200
    assert db_file.exists()
