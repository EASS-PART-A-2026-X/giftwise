"""One real flow in a real browser, against the real backend.

Needs both services running (see README). Run: uv run pytest e2e
"""

import os
import uuid

from playwright.sync_api import Page, TimeoutError, expect

URL = os.getenv("FRONTEND_URL", "http://localhost:8501")


def nav(page: Page, name: str):
    """A page in the navigation bar (a row of icons on a computer)."""
    return page.get_by_role("radio", name=name, exact=True)


def open_app(page: Page) -> None:
    page.goto(URL)
    skip = page.get_by_text("Skip ›")
    try:  # the intro plays on the first visit only; a reload goes straight on
        skip.click(timeout=3_000)
    except TimeoutError:
        pass
    expect(nav(page, "Home")).to_be_visible(timeout=15_000)


def test_add_person_survives_reload_then_delete_and_undo(page: Page):
    name = f"E2E {uuid.uuid4().hex[:6]}"  # unique, so old runs never clash
    open_app(page)

    nav(page, "Add a person").click()
    page.get_by_label("Name").last.fill(name)
    page.get_by_label("Interests").last.fill("yoga, coffee")
    page.get_by_role("button", name="Add person").click()
    expect(page.get_by_text(f"Added {name}.")).to_be_visible()  # a toast

    page.reload()  # a new session: the data must come from the backend
    open_app(page)
    nav(page, "People").click()
    page.get_by_placeholder("🔍 Search people").fill(name)
    page.get_by_placeholder("🔍 Search people").press("Enter")
    card = page.locator('[class*="st-key-pcard-"]').filter(has_text=name)
    expect(card).to_have_count(1)

    card.get_by_role("button", name="Open ›").click()
    expect(page.get_by_role("heading", name=name)).to_be_visible()
    page.get_by_role("button", name="Delete person").click()
    expect(page.get_by_text(f"Deleted {name} and their gifts.")).to_be_visible()
    expect(page.locator('[class*="st-key-pcard-"]').filter(has_text=name)).to_have_count(0)

    page.get_by_role("button", name="Undo").click()  # changed my mind
    expect(page.get_by_text("Undone.")).to_be_visible()
    page.get_by_placeholder("🔍 Search people").fill(name)
    page.get_by_placeholder("🔍 Search people").press("Enter")
    card = page.locator('[class*="st-key-pcard-"]').filter(has_text=name)
    expect(card).to_have_count(1)

    card.get_by_role("button", name="Open ›").click()  # clean up for real
    page.get_by_role("button", name="Delete person").click()
    page.get_by_role("button", name="✕").click()
    expect(page.locator('[class*="st-key-pcard-"]').filter(has_text=name)).to_have_count(0)
