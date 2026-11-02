# GiftWise

GiftWise remembers the people who matter to you, shows whose birthday is coming up, and keeps
track of gift ideas so you never scramble at the last minute or give the same present twice.

EASS course product (Class X, HIT, 2026–2027). It grows in three stages:

| Stage | Scope | Status |
| --- | --- | --- |
| EX1 | Backend: FastAPI + Pydantic + SQLite, tests, Docker | ✅ |
| EX2 | Browser frontend (Streamlit) | planned |
| EX3 | AI service (Pydantic AI) for gift suggestions + Docker Compose | planned |

## Architecture (EX1)

```
client (curl / browser at /docs) ──HTTP──▶ backend :8000 (FastAPI + Pydantic) ──▶ SQLite file
```

- `backend/app/models.py`: data models and validation rules (Pydantic / SQLModel)
- `backend/app/db.py`: database engine and one session per request
- `backend/app/birthdays.py`: birthday date logic (leap years, year wrap)
- `backend/app/main.py`: HTTP endpoints

Only the backend reads and writes the database.

## Requirements

- [uv](https://docs.astral.sh/uv/) 0.12 or newer (it installs Python 3.14 for the project)
- Docker, for the container run
- On Windows: run everything inside WSL 2 (Ubuntu), with the repository under `~`, not `/mnt/c`

## Configuration

Every setting is listed in [`.env.example`](.env.example) with its default. The defaults work as
they are, so a local run needs no configuration. To change a setting, export it as an environment
variable before starting the service.

| Service | Variable | Default | Meaning |
| --- | --- | --- | --- |
| backend | `DATABASE_URL` | `sqlite:///./data/app.db` | SQLite file location (relative to `backend/`) |

## Run locally

From the repository root:

```bash
cd backend
uv sync
uv run fastapi dev
```

Open <http://localhost:8000/docs> for the interactive API. The database file is created
automatically at `backend/data/app.db` on first start.

Quick check from a second terminal:

```bash
curl -s localhost:8000/health; echo
```

Expected: `{"status":"ok"}`.

## Run with Docker

Stop the local server first (Ctrl+C), since both use port 8000. From the repository root:

```bash
cd backend
docker build -t giftwise-backend .
docker run -d --name giftwise-backend -p 127.0.0.1:8000:8000 -v giftwise-data:/app/data giftwise-backend
curl -sS --retry 10 --retry-all-errors --retry-delay 1 localhost:8000/health; echo
```

Expected: `{"status":"ok"}`. The container runs as a non-root user (`docker exec giftwise-backend id`).

The data lives in the named volume `giftwise-data`, so it survives the container being removed:

| Command | Effect on data |
| --- | --- |
| `docker rm -f giftwise-backend` | container removed, data kept |
| `docker run ...` again with the same `-v giftwise-data:/app/data` | data is back |
| `docker volume rm giftwise-data` | data deleted |

To go back to the local run, remove the container first: `docker rm -f giftwise-backend`.

## Test

From the repository root:

```bash
cd backend
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Expected: `92 passed`, `All checks passed!` and `... files already formatted`. Each test uses its
own temporary SQLite file and needs no running server. `tests/test_persistence.py` checks that
data survives a restart; `tests/test_birthdays.py` pins "today" to a fixed date so results never
drift.

## API

| Method | Path | Success | Errors |
| --- | --- | --- | --- |
| GET | `/health` | 200 | — |
| POST | `/people` | 201 | 422 |
| GET | `/people` (optional `?q=` part of a name, `?relationship=`) | 200 | 422 |
| GET | `/people/upcoming` (optional `?days=`, 1–366, default 30) | 200 | 422 |
| GET | `/people/{id}` | 200 | 404, 422 |
| PATCH | `/people/{id}` | 200 | 404, 422 |
| DELETE | `/people/{id}` (also deletes their gifts) | 204 | 404, 422 |
| POST | `/people/{id}/gifts` | 201 | 404, 422 |
| GET | `/people/{id}/gifts` (optional `?status=`) | 200 | 404, 422 |
| GET | `/gifts/{id}` | 200 | 404, 422 |
| PATCH | `/gifts/{id}` | 200 | 404, 422 |
| DELETE | `/gifts/{id}` | 204 | 404, 422 |

Examples:

```bash
# add a person
curl -s -X POST localhost:8000/people -H 'Content-Type: application/json' \
  -d '{"name": "Noa", "relationship": "friend", "birthday": "1998-11-13", "interests": ["yoga", "coffee"], "default_budget": 200}'

# add a gift idea for person 1
curl -s -X POST localhost:8000/people/1/gifts -H 'Content-Type: application/json' \
  -d '{"title": "Cork yoga mat", "price": 150}'

# whose birthday is in the next 30 days?
curl -s localhost:8000/people/upcoming
```

### Validation rules

- Unknown fields are rejected (422) on every POST and PATCH; `id` and timestamps are set by the server
- Text fields are trimmed, so `"   "` counts as empty
- Person: `name` 1–100 characters; `relationship` one of `family`, `partner`, `friend`, `colleague`,
  `other`; `birthday` not in the future; `interests` / `dislikes` up to 20 items of 1–40 characters,
  duplicates removed (case-insensitive); `default_budget` 0–100,000 ₪; `notes` up to 2,000 characters
- Gift: `title` 1–120 characters; `occasion` one of `birthday` (default), `anniversary`, `holiday`,
  `wedding`, `other`; `price` 0–100,000 ₪; `status` one of `idea` (default), `planned`,
  `purchased`, `given`; `source` `manual` (default) or `ai`; `url` http(s) only; `reaction`
  (`loved`, `liked`, `meh`) only when the status is `given`
- PATCH re-validates the whole record after applying the changes, so cross-field rules also hold
  against stored values
- A birthday on 29 February is celebrated on 28 February in non-leap years

## AI-use note

<!-- Write this section yourself, in your own words: which tools you used, what help you got,
     and which checks you ran to verify it. The course asks for this; it is short. -->

- **Tools:** claude and gemini 
- **Help received:** planning, code writing, tests, README
- **How I verified it:** I ran the 92 tests, tested the /docs in Docker, including invalid input that received a 422, built and ran the API, and verified that data survives container deletion.Additionally, we collaboratively created a Word document explaining the entire codebase along with general insights essential for understanding and future project development.

## Open-source evidence

| # | Student (GitHub) | Official repository | License | Stars (date checked) | PR URL | Contribution summary | Merge evidence on main branch |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
