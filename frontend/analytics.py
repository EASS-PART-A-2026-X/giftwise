"""Product analytics with PostHog. The only file that talks to PostHog.

Off unless POSTHOG_API_KEY is set (tests and local runs send nothing). Events carry no
names or other personal data: only what happened and a few safe facts (a status, a count).
Each browser visit gets a random id, so PostHog can count visits without knowing who
anyone is. A problem with PostHog never breaks the app.
"""

import logging
import os
import uuid

from posthog import Posthog

API_KEY = os.getenv("POSTHOG_API_KEY", "")
HOST = os.getenv("POSTHOG_HOST", "https://us.i.posthog.com")

log = logging.getLogger(__name__)
_client: Posthog | None = None


def enabled() -> bool:
    return bool(API_KEY)


def new_visitor_id() -> str:
    return str(uuid.uuid4())


def _get_client() -> Posthog:
    global _client
    if _client is None:
        _client = Posthog(API_KEY, host=HOST)
    return _client


def track(visitor_id: str, event: str, properties: dict | None = None) -> None:
    """Send one event in the background. Does nothing when analytics is off."""
    if not enabled():
        return
    try:
        _get_client().capture(
            event,
            distinct_id=visitor_id,
            # anonymous: count visits and actions, no person profiles
            properties={**(properties or {}), "$process_person_profile": False},
        )
    except Exception:  # analytics must never break the app
        log.warning("PostHog capture failed", exc_info=True)
