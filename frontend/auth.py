"""Who is using the app.

With an [auth] section in Streamlit secrets, users sign in with Google (st.login) and
the id is Google's stable "sub" claim. Without it (local runs, tests) there is no sign-in
and everyone is one local user, so the app still runs with no setup. The deployed app
must have [auth] set.
"""

import os
from typing import TypedDict

import streamlit as st

LOCAL_USER = os.getenv("LOCAL_USER", "local")


class User(TypedDict):
    id: str
    name: str  # first name, for "Signed in as …"
    email: str | None  # from Google; None when sign-in is off
    full_name: str | None


def login_enabled() -> bool:
    try:
        return "auth" in st.secrets
    except Exception:  # no secrets file at all
        return False


def current_user() -> User | None:
    """The signed-in user, the local user when sign-in is off, or None (show sign-in)."""
    if not login_enabled():
        return {"id": LOCAL_USER, "name": "You", "email": None, "full_name": None}
    if not st.user.get("is_logged_in", False):
        return None
    name = st.user.get("given_name") or st.user.get("name") or st.user.get("email") or "you"
    return {
        "id": f"google:{st.user.get('sub')}",
        "name": str(name),
        "email": st.user.get("email"),
        "full_name": st.user.get("name"),
    }


def sign_in() -> None:
    st.login()


def sign_out() -> None:
    st.logout()
