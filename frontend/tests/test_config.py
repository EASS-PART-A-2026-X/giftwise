"""Streamlit Cloud reads .streamlit/config.toml at the repo root; locally we run from
frontend/. Both files must give the same look."""

import tomllib
from pathlib import Path

FRONTEND = Path(__file__).parent.parent


def load(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def test_root_config_matches_frontend_config():
    local = load(FRONTEND / ".streamlit" / "config.toml")
    cloud = load(FRONTEND.parent / ".streamlit" / "config.toml")
    # the cloud chooses its own address; everything else must be the same
    for key in ("address", "headless"):
        local["server"].pop(key, None)
    assert cloud == local
