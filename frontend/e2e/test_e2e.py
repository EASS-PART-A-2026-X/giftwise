"""One real flow in a real browser, against the real backend.

Needs both services running (see README). Run: uv run pytest e2e
"""

import os
import re
import uuid

from playwright.sync_api import Page, TimeoutError, expect

URL = os.getenv("FRONTEND_URL", "http://localhost:8501")


def open_app(page: Page) -> None:
    page.goto(URL)
    skip = page.get_by_text("Skip ›")
    try:  # the intro plays on the first visit only; a reload goes straight on
        skip.click(timeout=3_000)
    except TimeoutError:
        pass
    expect(page.get_by_role("tab", name="Home")).to_be_visible(timeout=15_000)


def test_add_person_survives_reload_then_delete(page: Page):
    name = f"E2E {uuid.uuid4().hex[:6]}"  # unique, so old runs never clash
    open_app(page)

    page.get_by_role("tab", name="Add a person").click()
    page.get_by_label("Name").last.fill(name)
    page.get_by_label("Interests").last.fill("yoga, coffee")
    page.get_by_role("button", name="Add person").click()
    expect(page.get_by_text(f"Added {name}.")).to_be_visible()

    page.reload()  # a new session: the data must come from the backend
    open_app(page)
    page.get_by_role("tab", name="People").click()
    card = page.get_by_test_id("stExpander").filter(has_text=re.compile(f"{name} · friend"))
    expect(card).to_be_visible()

    card.get_by_text(f"{name} · friend").click()  # open it
    card.get_by_role("button", name="Delete person").click()
    expect(page.get_by_text(f"Deleted {name} and their gifts.")).to_be_visible()
    page.get_by_role("tab", name="People").click()
    expect(page.get_by_text(re.compile(f"^{name} · "))).to_have_count(0)
