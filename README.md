# GiftWise

GiftWise remembers the people who matter to you, shows whose birthday is coming up, and keeps
track of gift ideas so you never scramble at the last minute or give the same present twice.

EASS course product (Class X, HIT, 2026–2027). It grows in three stages:

| Stage | Scope | Status |
| --- | --- | --- |
| EX1 | Backend: FastAPI + Pydantic + SQLite, tests, Docker | ✅ |
| EX2 | Browser frontend (Streamlit) | ✅ |
| EX3 | AI service (Pydantic AI) for gift suggestions + Docker Compose | planned |

## Architecture

```
browser ──▶ frontend :8501 (Streamlit) ──HTTP──▶ backend :8000 (FastAPI + Pydantic) ──▶ SQLite file
```

- `backend/app/models.py`: data models and validation rules (Pydantic / SQLModel)
- `backend/app/db.py`: database engine and one session per request
- `backend/app/birthdays.py`: birthday date logic (leap years, year wrap)
- `backend/app/main.py`: HTTP endpoints

- `frontend/api.py`: the only frontend file that talks HTTP; turns backend errors into sentences
- `frontend/streamlit_app.py`: the screens (Home dashboard, People, Add a person)
- `frontend/analytics.py`: the only file that talks to PostHog (off without a key)
- `frontend/cards.py`: HTML for the Home cards (tiles, next birthday, later this month)
- `frontend/intro.py`: the opening video, shown once per visit
- `frontend/background.py`: the winter-night picture behind the page, with snow, smoke, sparks and fire glow animated on top
- `frontend/style.py`: bubbly iPhone-style buttons, icon tabs with hover labels (CSS only)
- `frontend/style.py`: bubbly iPhone-style buttons and tabs (CSS only)
- `frontend/style.py`: bubbly iPhone-style buttons and tabs (CSS only)
- `frontend/style.py`: bubbly iPhone-style buttons and tabs (CSS only)
- `frontend/background.py`: the winter-night picture behind the page, with snow, smoke, sparks and fire glow animated on top
- `frontend/style.py`: bubbly iPhone-style buttons, icon tabs with hover labels (CSS only)
- `frontend/style.py`: bubbly iPhone-style buttons and tabs (CSS only)
- `frontend/style.py`: bubbly iPhone-style buttons and tabs (CSS only)
- `frontend/style.py`: bubbly iPhone-style buttons and tabs (CSS only)

Only the backend reads and writes the database. The frontend only calls the backend's HTTP API.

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
| frontend | `BACKEND_URL` | `http://localhost:8000` | where the frontend finds the backend |
| frontend | `POSTHOG_API_KEY` | empty (analytics off) | PostHog project key; never commit it |
| frontend | `POSTHOG_HOST` | `https://us.i.posthog.com` | PostHog region (`https://eu.i.posthog.com` for EU) |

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

### Run the frontend

Keep the backend running. In a second terminal, from the repository root:

```bash
cd frontend
uv sync
uv run streamlit run streamlit_app.py
```

Open <http://localhost:8501>. A 7-second opening video plays once per visit ("Skip ›" bottom right),
then the dashboard appears.

What you can do there:

- **Home**: counts (people, birthdays in the next 30 days, gifts still to buy) and the coming birthdays
- **People**: open a person to edit or delete them, and add, edit or delete their gift ideas
- **Add a person**: name is required; everything else is optional

Error states, to check by hand:

| Try this | You should see |
| --- | --- |
| Stop the backend (Ctrl+C), then reload the page | "Cannot reach the backend at http://localhost:8000. Start it (uv run fastapi dev in backend/) and reload the page." |
| Add a person with an interest longer than 40 characters | "Please fix: interests: …" with the backend's rule |
| A brand-new database | "No people yet. Add the first one in the 'Add a person' tab." |

## Live demo

- App: <https://giftwise.streamlit.app> (Streamlit Community Cloud)
- API: <https://giftwise-api-sd3e.onrender.com/docs> (Render, free instance)

Both deploy automatically on every push to `main`. Limits of the free hosting:

- The backend sleeps after about 15 minutes without visits. The first page load after a break
  can take up to a minute; if the page shows an error, wait a moment and refresh.
- When the backend sleeps or redeploys, its SQLite file is reset, so live data is gone after
  about 15 minutes without visits. Treat it as a demo.
- There is no login yet: everyone sees the same list, so do not enter real people's details.

Planned: keep the data in a free PostgreSQL database (Neon), so it survives sleeps and deploys,
and Google sign-in so each user sees only their own list (in progress on the `feature-login`
branch).

How it is set up:

| Service | Platform | Settings |
| --- | --- | --- |
| backend | Render web service | Docker, root directory `backend`, env `PORT=8000`, health check `/health` |
| frontend | Streamlit Community Cloud | main file `frontend/streamlit_app.py`, Python 3.14, secrets `BACKEND_URL` and `POSTHOG_API_KEY` |

Streamlit Cloud runs the app from the repository root, so it reads `.streamlit/config.toml` there;
`frontend/tests/test_config.py` checks that it matches `frontend/.streamlit/config.toml`.

## Analytics

`frontend/analytics.py` sends product events to [PostHog](https://posthog.com) when
`POSTHOG_API_KEY` is set. Each visit gets a random id; events carry no names or other personal
data.

| Event | When | Properties |
| --- | --- | --- |
| `app_opened` | a new visit | none |
| `person_added` | a person is added | `relationship`, `has_birthday`, `interests` (count) |
| `person_updated` / `person_deleted` | a person is saved / deleted | `has_birthday` / `gifts` (count) |
| `gift_added` | a gift idea is added | `status`, `has_price` |
| `gift_updated` | a gift is saved | `status_from`, `status_to`, `reaction` |
| `gift_deleted` | a gift is deleted | `status` |
| `error_shown` | an error message is shown | `kind`, `status` (HTTP code, if any) |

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

### Backend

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

### Frontend

From the repository root:

```bash
cd frontend
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Expected: `25 passed`, `All checks passed!` and `... files already formatted`. These need no running
server: `tests/test_app.py` runs the page with Streamlit's `AppTest` and fakes the backend with
`respx`, checking the exact JSON each form sends and every error message.
`tests/test_boundary.py` checks that only `api.py` talks HTTP.

One end-to-end test runs a real browser against both real services: it adds a person, reloads,
finds them, and deletes them. Start the backend and the frontend (above), then, in a third terminal:

```bash
cd frontend
uv run playwright install chromium   # first time only
uv run pytest e2e
```

Expected: `1 passed`. It uses a unique name each run and deletes it at the end.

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

## Credits

Opening video: "Santa sleigh" by doktorkleinmusic on
[Pixabay](https://pixabay.com/videos/id-319696/), under the Pixabay Content License. Trimmed and sped
up, no sound.

Background picture (`frontend/static/winter-night.jpg`): generated with an AI image tool for this
project; the animation on top of it is drawn in code.

## AI-use note

<!-- Write this section yourself, in your own words: which tools you used, what help you got,
     and which checks you ran to verify it. The course asks for this; it is short. -->
### EX1 (backend)

- **Tools:** Claude and Gemini
- **Help received:** planning, code writing, tests, README
- **How I verified it:** I ran the 92 tests, tried the API in /docs including invalid input that returned 422, built and ran the Docker image, and verified that data survives deleting the container. I also used an AI-written explanation of the codebase to study and understand every file before submitting.

### EX2 (frontend)

- **Tools:** Claude, ffmpeg (video editing)
- **Help received:**  Claude wrote the Streamlit frontend (screens, the API client, the opening video) and the automated tests. I chose the design, the video and its timing.
- **How I verified it:** I ran the 15 tests and the browser test (Playwright), and checked by hand: adding a person and a gift, the dashboard updating, the backend being down, and a 422 validation error. I found a bug myself (the page jumped back to Home and hid the error message), asked for a fix, and checked that it works.

## Open-source evidence

| # | Student (GitHub) | Official repository | License | Stars (date checked) | PR URL | Contribution summary | Merge evidence on main branch |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
