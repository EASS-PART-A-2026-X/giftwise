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
    link_people_to_users(target)
    make_views(target)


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


def link_people_to_users(target) -> None:
    """Databases made before the appuser table existed: give every owner a user row, then
    (PostgreSQL) make person.owner point to appuser.id like a new database does."""
    with target.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO appuser (id, created_at, last_seen) "
                "SELECT DISTINCT p.owner, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP FROM person p "
                "WHERE p.owner NOT IN (SELECT id FROM appuser)"
            )
        )
    if target.dialect.name != "postgresql":
        return  # SQLite cannot add a foreign key later; new SQLite files already have it
    keys = inspect(target).get_foreign_keys("person")
    if not any(k["referred_table"] == "appuser" for k in keys):
        with target.begin() as conn:
            conn.execute(
                text(
                    "ALTER TABLE person ADD CONSTRAINT person_owner_fkey "
                    "FOREIGN KEY (owner) REFERENCES appuser (id)"
                )
            )


# Two read-only views for looking at the data in the database console (Neon → Tables).
VIEWS = {
    "users_overview": """
        SELECT u.email, u.name, COUNT(p.id) AS people, COUNT(p.birthday) AS birthdays,
               u.created_at AS first_seen, u.last_seen, u.id AS user_id
        FROM appuser u LEFT JOIN person p ON p.owner = u.id
        GROUP BY u.id, u.email, u.name, u.created_at, u.last_seen""",
    "user_birthdays": """
        SELECT u.email AS user_email, u.name AS user_name, p.name AS person,
               p.relationship, p.birthday, p.id AS person_id, u.id AS user_id
        FROM appuser u JOIN person p ON p.owner = u.id""",
}


def drop_views(target) -> None:
    with target.begin() as conn:
        for name in VIEWS:
            conn.execute(text(f"DROP VIEW IF EXISTS {name}"))


def make_views(target) -> None:
    drop_views(target)
    with target.begin() as conn:
        for name, query in VIEWS.items():
            conn.execute(text(f"CREATE VIEW {name} AS {query}"))


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session
