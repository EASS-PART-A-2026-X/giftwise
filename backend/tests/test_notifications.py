"""Phone notifications: what to send on which day, linking a phone, and the daily run."""

from datetime import date

import pytest

import app.main as app_main
from app.main import PushGone, get_sender, israel_today
from app.notifications import Someone, notices_for

SUB = {"endpoint": "https://push.example.com/abc", "keys": {"p256dh": "key", "auth": "secret"}}


def people(*rows):
    return [
        Someone(id=i, name=n, birthday=b, gift_title=t, gift_status=s)
        for i, (n, b, t, s) in enumerate(rows, start=1)
    ]


# ---------- notices_for: pure rules ----------


def test_sunday_sends_the_week():
    friends = people(("Noa", date(1990, 11, 3), None, None), ("Dan", date(1985, 11, 9), None, None))
    sunday = date(2026, 11, 1)  # also the 1st: month summary too
    kinds = {n.kind: n for n in notices_for(friends, sunday)}
    assert "Noa (Tue 3)" in kinds["week"].body
    assert "Dan" not in kinds["week"].body  # next Monday is outside the week
    assert "Noa (3)" in kinds["month"].body and "Dan (9)" in kinds["month"].body


def test_ordinary_day_sends_nothing_without_birthday_tomorrow():
    friends = people(("Noa", date(1990, 11, 20), None, None))
    assert notices_for(friends, date(2026, 11, 4)) == []  # a Wednesday


def test_day_before_mentions_the_gift():
    friends = people(
        ("Noa", date(1990, 11, 5), "Yoga mat", "purchased"), ("Dan", date(1990, 11, 5), None, None)
    )
    notes = {
        n.title: n.body for n in notices_for(friends, date(2026, 11, 4)) if n.kind == "tomorrow"
    }
    assert notes["Tomorrow is Noa's birthday 🎁"] == "Gift: Yoga mat (bought)"
    assert "No gift yet" in notes["Tomorrow is Dan's birthday 🎁"]


def test_week_crosses_new_year():
    friends = people(("Noa", date(2000, 1, 2), None, None))
    week = [n for n in notices_for(friends, date(2026, 12, 27)) if n.kind == "week"]
    assert week and "Noa" in week[0].body


def test_no_week_notice_when_nobody_has_a_birthday():
    assert notices_for([], date(2026, 11, 1)) == []


# ---------- linking a phone ----------


@pytest.fixture
def sent(client):
    log = []
    app_main.app.dependency_overrides[get_sender] = lambda: (
        lambda device, n: log.append((device.endpoint, n.key))
    )
    app_main.app.dependency_overrides[israel_today] = lambda: date(2026, 11, 4)
    yield log


@pytest.fixture
def cron(monkeypatch):
    monkeypatch.setattr(app_main, "CRON_TOKEN", "cron-secret")
    return {"Authorization": "Bearer cron-secret"}


def link_phone(client, endpoint=SUB["endpoint"], user="user-a"):
    code = client.post("/notifications/link", headers={"X-User": user}).json()["code"]
    sub = {**SUB, "endpoint": endpoint}
    return client.post("/notifications/devices", json={"code": code.lower(), "subscription": sub})


def test_link_code_turns_a_phone_on(client):
    assert client.get("/notifications").json() == {"devices": 0}
    response = link_phone(client)
    assert response.status_code == 201
    assert client.get("/notifications").json() == {"devices": 1}
    link_phone(client)  # same phone again: still one
    assert client.get("/notifications").json() == {"devices": 1}


def test_wrong_code_is_refused(client):
    response = client.post("/notifications/devices", json={"code": "ZZZZZZ", "subscription": SUB})
    assert response.status_code == 404


def test_expired_code_is_refused(client, monkeypatch):
    code = client.post("/notifications/link").json()["code"]
    later = app_main.utcnow() + app_main.CODE_LIFETIME * 2
    monkeypatch.setattr(app_main, "utcnow", lambda: later)
    response = client.post("/notifications/devices", json={"code": code, "subscription": SUB})
    assert response.status_code == 404


def test_push_address_must_be_https(client):
    code = client.post("/notifications/link").json()["code"]
    bad = {**SUB, "endpoint": "http://push.example.com/x"}
    assert (
        client.post("/notifications/devices", json={"code": code, "subscription": bad}).status_code
        == 422
    )


def test_turn_off_removes_only_my_phones(client):
    link_phone(client)
    link_phone(client, "https://push.example.com/b", user="user-b")
    assert client.delete("/notifications/devices").json() == {"removed": 1}
    assert client.get("/notifications", headers={"X-User": "user-b"}).json() == {"devices": 1}


def test_public_key(client, monkeypatch):
    assert client.get("/notifications/public-key").status_code == 503
    monkeypatch.setattr(app_main, "VAPID_PUBLIC_KEY", "BPublic")
    assert client.get("/notifications/public-key").json() == {"key": "BPublic"}


def test_cors_allows_the_landing_page(client):
    response = client.options(
        "/notifications/devices",
        headers={
            "Origin": app_main.LANDING_ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.headers["access-control-allow-origin"] == app_main.LANDING_ORIGIN


# ---------- the daily run ----------


def test_run_needs_the_cron_token(client, cron):
    assert client.post("/notifications/run").status_code == 401
    assert (
        client.post("/notifications/run", headers={"Authorization": "Bearer nope"}).status_code
        == 401
    )


def test_run_sends_once(client, make_person, make_gift, sent, cron):
    noa = make_person(name="Noa", birthday="1990-11-05")
    make_gift(noa["id"], title="Yoga mat", status="idea")
    make_gift(noa["id"], title="Book", status="purchased")
    make_person(name="Dan", birthday="1990-12-25")
    link_phone(client)
    result = client.post("/notifications/run", headers=cron).json()
    assert result["sent"] == 1 and result["day"] == "2026-11-04"
    assert sent == [(SUB["endpoint"], f"tomorrow:2026-11-05:{noa['id']}")]
    again = client.post("/notifications/run", headers=cron).json()
    assert again["sent"] == 0 and len(sent) == 1  # never twice


def test_run_skips_other_users_and_gone_phones(client, make_person, cron):
    make_person(name="Noa", birthday="1990-11-05")
    link_phone(client)
    link_phone(client, "https://push.example.com/other", user="user-b")  # no people

    def gone(device, notice):
        raise PushGone

    app_main.app.dependency_overrides[get_sender] = lambda: gone
    app_main.app.dependency_overrides[israel_today] = lambda: date(2026, 11, 4)
    result = client.post("/notifications/run", headers=cron).json()
    assert result["removed"] == 1 and result["sent"] == 0
    assert client.get("/notifications").json() == {"devices": 0}
    assert client.get("/notifications", headers={"X-User": "user-b"}).json() == {"devices": 1}


def test_delete_my_data_removes_phones(client, make_person):
    make_person()
    link_phone(client)
    client.post("/notifications/link")
    assert client.delete("/me").status_code == 200
    assert client.get("/notifications").json() == {"devices": 0}


def test_notify_page_needs_no_api_token(client, monkeypatch):
    code = client.post("/notifications/link").json()["code"]
    monkeypatch.setattr(app_main, "API_TOKEN", "app-only")
    response = client.post("/notifications/devices", json={"code": code, "subscription": SUB})
    assert response.status_code == 201
    assert client.get("/notifications").status_code == 401  # the app's own calls still need it
