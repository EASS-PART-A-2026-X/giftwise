"""The UI may import Streamlit, api.py, intro.py and a few standard modules:
nothing that talks to the network or the database by itself."""

import ast
from pathlib import Path

ROOT = Path(__file__).parent.parent


def imported_modules(path: Path) -> set[str]:
    names = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return names


def test_page_only_uses_the_api_module():
    assert imported_modules(ROOT / "streamlit_app.py") <= {
        "analytics",
        "api",
        "auth",
        "background",
        "calendar_ics",
        "cards",
        "datetime",
        "html",
        "insights",
        "intro",
        "privacy",
        "sample",
        "streamlit",
        "string",
        "style",
    }


def test_intro_does_no_io_but_reading_its_own_files():
    assert imported_modules(ROOT / "intro.py") <= {"base64", "pathlib", "streamlit"}


def test_background_does_no_io():
    assert imported_modules(ROOT / "background.py") <= {"base64", "random", "streamlit"}


def test_style_is_only_css():
    assert imported_modules(ROOT / "style.py") <= {"streamlit"}


def test_cards_only_build_html():
    assert imported_modules(ROOT / "cards.py") <= {
        "api",
        "calendar",
        "datetime",
        "html",
        "insights",
    }


def test_helpers_are_pure():
    assert imported_modules(ROOT / "insights.py") <= {"api", "datetime", "urllib", "zoneinfo"}
    assert imported_modules(ROOT / "calendar_ics.py") <= {"datetime"}
    assert imported_modules(ROOT / "sample.py") <= {"datetime"}
    assert imported_modules(ROOT / "privacy.py") == set()


def test_only_analytics_imports_posthog():
    users = {p.name for p in ROOT.glob("*.py") if "posthog" in imported_modules(p)}
    assert users == {"analytics.py"}


def test_auth_only_uses_streamlit():
    assert imported_modules(ROOT / "auth.py") <= {"os", "streamlit", "typing"}


def test_only_api_imports_httpx():
    users = {p.name for p in ROOT.glob("*.py") if "httpx" in imported_modules(p)}
    assert users == {"api.py"}
