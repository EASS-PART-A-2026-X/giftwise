"""Database connection.

DATABASE_URL picks the database: a SQLite file by default (local runs, tests, Docker), or
PostgreSQL when deployed (a free Neon database), so data survives restarts. Tables are
created on startup, so a fresh database needs no manual step.
"""

import os
from collections.abc import Iterator
from pathlib import Path

from sqlalchemy import event, inspect, text
from sqlmodel import Session, SQLModel, create_engine

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "app.db"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH}")


def normalize_url(url: str) -> str:
    """Use the psycopg 3 driver for PostgreSQL URLs as hosting sites hand them out."""
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url.removeprefix(prefix)
    return url


def make_engine(url: str):
    url = normalize_url(url)
    if not url.startswith("sqlite"):
        # pre_ping: a hosted database closes idle connections; test each one before use.
        return create_engine(url, pool_pre_ping=True, pool_recycle=300)

    if url.startswith("sqlite:///"):
        Path(url.removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)
    # check_same_thread=False: FastAPI may serve one request on several threads.
    engine = create_engine(url, connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def _enable_foreign_keys(dbapi_connection, _record):
        # SQLite ignores foreign keys unless asked; this makes ON DELETE CASCADE work.
        dbapi_connection.execute("PRAGMA foreign_keys=ON")

    return engine


engine = make_engine(DATABASE_URL)


def init_db(target=None) -> None:
    target = target or engine
    SQLModel.metadata.create_all(target)
    add_owner_column(target)


def add_owner_column(target) -> None:
    """Databases made before sign-in existed have no person.owner column: add it.

    Their people get owner '' and so belong to nobody: no signed-in user sees them.
    """
    columns = {c["name"] for c in inspect(target).get_columns("person")}
    if "owner" not in columns:
        with target.begin() as conn:
            conn.execute(
                text("ALTER TABLE person ADD COLUMN owner VARCHAR(255) NOT NULL DEFAULT ''")
            )
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_person_owner ON person (owner)"))


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session
