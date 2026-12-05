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
browser ──▶ frontend :8501 (Streamlit) ──HTTP──▶ backend :8000 (FastAPI + Pydantic) ──▶ SQLite file (local) / PostgreSQL (deployed)
   │
   └──▶ landing page (static HTML) ──links──▶ the app
```

- `backend/app/models.py`: data models and validation rules (Pydantic / SQLModel)
- `backend/app/db.py`: database engine and one session per request
- `backend/app/birthdays.py`: birthday date logic (leap years, year wrap)
- `backend/app/main.py`: HTTP endpoints

- `frontend/api.py`: the only frontend file that talks HTTP; turns backend errors into sentences.
  For speed it keeps one connection pool, loads all gifts in one call (`GET /gifts`) and keeps
  each user's reads for a minute; any change the user makes drops their copy at once
- `frontend/streamlit_app.py`: the screens (Home, People, Calendar, Ideas, Add a person), navigation and Undo
- `frontend/analytics.py`: the only file that talks to PostHog (off without a key)
- `frontend/auth.py`: who the user is (Google sign-in via `st.login`, or one local user)
- `frontend/cards.py`: HTML for the cards (tiles, next birthday, people, calendar, year summary)
- `frontend/insights.py`: money spent, budgets, the get-started checklist, share text (pure functions)
- `frontend/calendar_ics.py`: birthday reminders as an `.ics` file for Google / Apple / Outlook calendar
- `frontend/sample.py`: three sample people, so a new user can try the app in one click
- `frontend/privacy.py`: the privacy policy, at `/?page=privacy` (Google sign-in links to it)
- `frontend/intro.py`: the slogan (the opening video moved to the landing page)
- `frontend/background.py`: the winter-night picture behind the page, with snow, smoke, sparks and fire glow animated on top
- `frontend/style.py`: the look (CSS only): rustic Christmas to match the landing page (cream paper,
  plaid ribbon, string lights, a wooden board for the next birthday, barn-red buttons), a bottom
  tab bar and a round + button on every screen

- `landing/index.html`: the landing page, one static HTML file: the intro video, an example
  "departures board" of birthdays, the app on a laptop and a phone, "How it works", gift tags;
  and `landing/perfect-gift.html`, a guide to choosing the perfect gift and when, with the
  research behind it, a gift compass and a card writer. See [landing/README.md](landing/README.md)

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
| backend | `DATABASE_URL` | `sqlite:///./data/app.db` | SQLite file location (relative to `backend/`), or a `postgresql://…` URL |
| backend + frontend | `API_TOKEN` | empty (not checked) | shared secret: the backend only answers a frontend that sends it; must be the same in both |
| frontend | `LOCAL_USER` | `local` | the user id when sign-in is off (local runs) |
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

Open <http://localhost:8501>: the dashboard appears straight away. With sign-in on, a signed-out
visitor first sees a two-part sign-in screen: "Welcome back to the people who matter" with
"Sign in with Google" on the left, a picture of the idea on the right.

What you can do there:

- **Home**: a get-started checklist, counts (people, birthdays in 30 days, money spent this year),
  the next birthday with its budget bar and last year's gift, and who else is coming up
- **People**: search, then open a person: their gifts (with status and reaction), budget,
  "Share ideas on WhatsApp" so family does not buy the same thing, and their birthday as a calendar file
- **Calendar**: the whole year month by month, "Add all birthdays to my calendar" (alerts a week
  and a day before), and a summary of the year in gifts
- **Ideas**: AI gift suggestions, marked "Coming soon" (EX3), with a link to the gift guide meanwhile
- **Add a person** (the round + at the bottom right): name is required; everything else is optional

Every save or delete can be undone from the bar at the top. At the bottom of every page:
the privacy policy, and "Delete my data", which deletes all of the user's people and gifts
(after typing DELETE) and signs them out. A brand-new user can click
"or try it with sample people" to see the app filled in, then undo it; the landing page's
"Try it in 10 seconds" does the same by opening the app with `?sample=1` (only on an empty list,
once). The navigation is a tab bar at the bottom, on a phone and on a computer alike.
"← GiftWise home" at the top and "About GiftWise" at the bottom open the landing page;
"Gift guide" at the bottom opens the perfect-gift guide.

Error states, to check by hand:

| Try this | You should see |
| --- | --- |
| Stop the backend (Ctrl+C), then reload the page | "Cannot reach the backend at http://localhost:8000. Start it (uv run fastapi dev in backend/) and reload the page." |
| Add a person with an interest longer than 40 characters | "Please fix: interests: …" with the backend's rule |
| A brand-new database | "Who's celebrating next?" with "+ Add your first person" and "or try it with sample people" |

## Live demo

- Landing page: <https://giftwise-uy37.onrender.com> (Render, free static site), and the
  gift guide: <https://giftwise-uy37.onrender.com/perfect-gift.html>
- App: <https://giftwise.streamlit.app> (Streamlit Community Cloud)
- API: <https://giftwise-api-sd3e.onrender.com/docs> (Render, free instance)

All three deploy automatically on every push to `main`. The free plans put the backend and the
app to sleep when nobody visits; a 10-minute ping and a 6-hour GitHub Action keep them awake
(see "Keep it awake" in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)). The data lives in
a free PostgreSQL database on [Neon](https://neon.tech), so it survives sleeps and deploys.

How it is set up:

| Service | Platform | Settings |
| --- | --- | --- |
| backend | Render web service | Docker, root directory `backend`, env `PORT=8000`, `API_TOKEN` and `DATABASE_URL` (the Neon connection string), health check `/health` |
| database | Neon (free) | one PostgreSQL database; the backend creates the tables on startup |
| landing | Render static site | no root directory, publish directory `landing`, build command `echo static` |
| frontend | Streamlit Community Cloud | main file `frontend/streamlit_app.py`, Python 3.14, secrets `BACKEND_URL`, `API_TOKEN`, `POSTHOG_API_KEY` and `[auth]` (see Sign-in) |

Step-by-step setup, where every secret lives, day-to-day checks and the problems we hit:
[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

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
| `sign_in_shown` / `signed_in` | the sign-in screen is shown / a user is signed in | none |
| `sample_data_added` | "try it with sample people" is clicked | none |
| `undone` | Undo is clicked | `kind` (what was undone) |
| `data_deleted` | a user deletes all their data | `people` (count) |

## Phone notifications

In Calendar, "🔔 Phone notifications" links a phone (Android, or iPhone from the Home Screen)
to the user's list. GiftWise then sends a notification every Sunday (birthdays this week), on the
1st of the month (birthdays this month) and the day before each birthday (with how the gift is
going). Set-up and how it works: "Phone notifications" in
[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Sign-in

Each user signs in with Google and sees only their own people and gifts.

- The frontend signs users in with `st.login()` (`frontend/auth.py`) and sends the user's id
  (Google's stable `sub`, as `google:<sub>`) in the `X-User` header of every backend call.
  Once per visit it also sends the user's Google email and name (`PUT /me`).
- The backend keeps one row per user in the `appuser` table (id, email, name, first and last
  visit); the row is made on the user's first request. Each person's `owner` points to it
  (a foreign key), and every query is filtered by it.
  Someone else's person or gift answers 404, as if it did not exist.
- The backend is public, so it trusts `X-User` only from a caller that also sends
  `Authorization: Bearer <API_TOKEN>`: the frontend. Set the same `API_TOKEN` on both.
- Without an `[auth]` section in Streamlit secrets, sign-in is off and everyone is the one
  local user (`LOCAL_USER`). This is how local runs and the tests work. The deployed app must
  have `[auth]`.
- Databases from before sign-in get the `owner` column on startup; their old rows belong to
  nobody and no longer show.

### Set it up

1. In [Google Cloud Console](https://console.cloud.google.com/), create a project, configure the
   OAuth consent screen (External; Branding needs the home page and the privacy policy
   `https://giftwise.streamlit.app/?page=privacy`, then Audience → Publish app), and create
   an OAuth client of type
   "Web application" with these authorized redirect URIs:
   `https://giftwise.streamlit.app/oauth2callback` and `http://localhost:8501/oauth2callback`.
2. Make a random token: `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`.
   Run it twice: one value for `API_TOKEN`, one for `cookie_secret`.
3. Render, backend service, Environment: add `API_TOKEN` (and `DATABASE_URL`, see Live demo).
4. Streamlit Cloud, app Settings, Secrets (top-level keys first, then the `[auth]` table):

   ```toml
   BACKEND_URL = "https://giftwise-api-sd3e.onrender.com"
   API_TOKEN = "<the same token as on Render>"
   POSTHOG_API_KEY = "phc_..."
   POSTHOG_HOST = "https://us.i.posthog.com"

   [auth]
   redirect_uri = "https://giftwise.streamlit.app/oauth2callback"
   cookie_secret = "<another random token>"
   client_id = "<from Google>"
   client_secret = "<from Google>"
   server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"
   ```

   Then reboot the app. To try sign-in locally, put the same `[auth]` table (with the
   localhost `redirect_uri`) in `.streamlit/secrets.toml` at the repository root, and run
   `uv run --project frontend streamlit run frontend/streamlit_app.py` from the root.
   Both secrets files are in `.gitignore`.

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

Expected: `110 passed`, `All checks passed!` and `... files already formatted`. Each test uses its
own temporary SQLite file and needs no running server. To run the same tests on PostgreSQL, set
`TEST_DATABASE_URL` to an empty database (every test drops the tables first). `tests/test_persistence.py` checks that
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

Expected: `60 passed`, `All checks passed!` and `... files already formatted`. These need no running
server: `tests/test_app.py` runs the page with Streamlit's `AppTest` and fakes the backend with
`respx`, checking the exact JSON each form sends, every error message, navigation and Undo.
`tests/test_helpers.py` checks the money sums, the calendar file and the sample data.
`tests/test_boundary.py` checks that only `api.py` talks HTTP and that `style.py` is only CSS.

The landing page has no build and no tests of its own: open it with
`cd landing && python3 -m http.server 8080`, then <http://localhost:8080>.

One end-to-end test runs a real browser against both real services: it adds a person, reloads,
finds them, deletes them, undoes the delete, and deletes them again. Start the backend and the frontend (above), then, in a third terminal:

```bash
cd frontend
uv run playwright install chromium   # first time only
uv run pytest e2e
```

Expected: `1 passed`. It uses a unique name each run and deletes it at the end.

## API

Every path except `/health` needs an `X-User` header (the user's id; 422 without it). When the
backend has `API_TOKEN` set, it also needs `Authorization: Bearer <API_TOKEN>` (401 without it).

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
| GET | `/gifts`: every gift of every person of this user, newest first (the app loads them in one call) | 200 | 422 |
| GET | `/gifts/{id}` | 200 | 404, 422 |
| PATCH | `/gifts/{id}` | 200 | 404, 422 |
| DELETE | `/gifts/{id}` | 204 | 404, 422 |
| PUT | `/me` `{"email", "name"}`: who this user is (from Google) | 200 | 422 |
| DELETE | `/me`: this user's row and all their people, gifts and phones, answers `{"deleted_people": n}` | 200 | 422 |
| GET | `/notifications`: how many phones get this user's notifications | 200 | 422 |
| POST | `/notifications/link`: a 6-letter code for the notify page, good for 15 minutes | 200 | 422 |
| DELETE | `/notifications/devices`: turn notifications off on all of this user's phones | 200 | 422 |

Used by the landing page's notify page and by cron-job.org (no `X-User`, no `API_TOKEN`):

| Method | Path | Success | Errors |
| --- | --- | --- | --- |
| GET | `/notifications/public-key`: the VAPID public key | 200 | 503 (not set up) |
| POST | `/notifications/devices` `{"code", "subscription"}`: link this phone | 201 | 404 (wrong or expired code), 422 |
| POST | `/notifications/run` with `Authorization: Bearer <CRON_TOKEN>`: send today's notifications | 200 | 401 |

Examples:

```bash
# add a person
curl -s -X POST localhost:8000/people -H 'X-User: me' -H 'Content-Type: application/json' \
  -d '{"name": "Noa", "relationship": "friend", "birthday": "1998-11-13", "interests": ["yoga", "coffee"], "default_budget": 200}'

# add a gift idea for person 1
curl -s -X POST localhost:8000/people/1/gifts -H 'X-User: me' -H 'Content-Type: application/json' \
  -d '{"title": "Cork yoga mat", "price": 150}'

# whose birthday is in the next 30 days?
curl -s -H 'X-User: me' localhost:8000/people/upcoming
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

Opening video (shown on the landing page): "Santa sleigh" by doktorkleinmusic on
[Pixabay](https://pixabay.com/videos/id-319696/), under the Pixabay Content License. Trimmed and sped
up, no sound.

Background picture (`frontend/static/winter-night.jpg`): generated with an AI image tool for this
project; the animation on top of it is drawn in code. The landing page shows the same opening
video (`landing/hero.mp4`, re-encoded smaller, no sound).

Fonts, from Google Fonts under the SIL Open Font License: Archivo Black, Big Shoulders Display,
DM Mono, Instrument Serif and Inter.

## AI-use note

<!-- Write this section yourself, in your own words: which tools you used, what help you got,
     and which checks you ran to verify it. The course asks for this; it is short. -->

- **Tools:** …
- **Help received:** …
- **How I verified it:** …

## Open-source evidence

| # | Student (GitHub) | Official repository | License | Stars (date checked) | PR URL | Contribution summary | Merge evidence on main branch |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
