"""Which database DATABASE_URL picks."""

from app.db import make_engine, normalize_url


def test_postgres_urls_use_psycopg_3():
    neon = "postgresql://u:p@ep-x.neon.tech/giftwise?sslmode=require"
    assert normalize_url(neon) == "postgresql+psycopg://u:p@ep-x.neon.tech/giftwise?sslmode=require"
    assert normalize_url("postgres://u:p@h/db") == "postgresql+psycopg://u:p@h/db"


def test_sqlite_urls_stay_as_they_are():
    assert normalize_url("sqlite:////app/data/app.db") == "sqlite:////app/data/app.db"


def test_engine_kind_follows_the_url(tmp_path):
    assert make_engine(f"sqlite:///{tmp_path / 'a.db'}").dialect.name == "sqlite"
    postgres = make_engine("postgresql://u:p@localhost:1/db")  # not connected yet
    assert (postgres.dialect.name, postgres.dialect.driver) == ("postgresql", "psycopg")
    assert postgres.pool._pre_ping
