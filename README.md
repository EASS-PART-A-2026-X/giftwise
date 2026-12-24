# GiftWise

[![CI](https://github.com/EASS-PART-A-2026-X/giftwise/actions/workflows/ci.yml/badge.svg)](https://github.com/EASS-PART-A-2026-X/giftwise/actions/workflows/ci.yml)
![Python 3.14](https://img.shields.io/badge/Python-3.14-3776ab?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-ff4b4b?logo=streamlit&logoColor=white)
![Pydantic AI](https://img.shields.io/badge/Pydantic_AI-e92063?logo=pydantic&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini_3.5_Flash--Lite-8e75b2?logo=googlegemini&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169e1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker_Compose-2496ed?logo=docker&logoColor=white)

**The right gift, for the right person, right on time.** Add the people you care about, and
GiftWise counts down to every birthday, suggests gift ideas that fit each person, keeps the ones
you like, and reminds your phone before the day comes.

<p align="center">
  <a href="https://giftwise-uy37.onrender.com"><img src="docs/images/hero.webp" alt="The GiftWise landing page: Nobody forgets a birthday on purpose." width="100%"></a>
</p>

<p align="center">
  <b><a href="https://giftwise.streamlit.app/?embed=true&intro=seen">🎁 Open the app</a></b> ·
  <b><a href="https://youtu.be/KA0BLADmX8w">▶️ Watch the demo (2:15)</a></b> ·
  <b><a href="https://youtu.be/O0E2EBtGJU4">▶ EX3 demo (4:00)</a></b> ·
  <a href="https://giftwise-uy37.onrender.com">Landing page</a>
</p>

<sub>Free hosting: the first visit after a quiet night can take up to a minute while the server
wakes up. The app says so, and tries again by itself.</sub>

[Course checklist](#course-checklist) · [The app](#the-app) · [What it is](#what-it-is) ·
[How it works](#how-it-works) · [Run it](#run-locally) · [Docker Compose](#run-with-docker-compose) ·
[Security](#accounts-and-security) · [Privacy](#analytics) · [AI gift ideas](#ai-gift-ideas) ·
[How the AI path fails](#how-the-ai-path-fails) · [How the AI is evaluated](#how-the-ai-is-evaluated) ·
[Tests](#test) · [API](#api) · [Limitations](#known-limitations) · [AI use](#ai-use-note) ·
[Open source](#open-source-evidence)

## Course checklist

- ✅ **EX1, backend:** FastAPI + Pydantic CRUD for people and gifts, strict validation, SQLite
  that survives restarts, Docker, and tests ([API](#api), [Tests](#test))
- ✅ **EX2, frontend:** a Streamlit app on the same API with Google sign-in, loading, empty and
  error states, Undo, sample people, phone notifications and its own tests
  ([The app](#the-app))
- ✅ **EX3, AI and operations:** a separate Pydantic AI service with a real model (Gemini),
  rules enforced in code, Docker Compose for all three services, failure tests, an evaluation
  set with real-model results, CI on every push, a runbook and a free live deployment
  ([AI gift ideas](#ai-gift-ideas), [EX3 submission](#ex3-submission))
- 🎬 **Demo video:** [youtu.be/KA0BLADmX8w](https://youtu.be/KA0BLADmX8w)
- 🎥 **EX3 demo:** [youtu.be/O0E2EBtGJU4](https://youtu.be/O0E2EBtGJU4)
- 🏷️ **Release:** tag `v1.0.0` on the submitted commit

## The app

Screenshots use made-up people; the gift ideas are real answers from Gemini 3.5 Flash-Lite.

<table>
  <tr>
    <td width="33%"><img src="docs/images/step-remember.jpg" alt="The Add a person panel: name, relationship, birthday, interests, dislikes and budget"></td>
    <td width="33%"><img src="docs/images/step-choose.jpg" alt="The Gift ideas by AI panel: four ideas for Maya, each with a price, Save to their list and Find it"></td>
    <td width="33%"><img src="docs/images/step-remind.jpg" alt="Home at night: Maya's birthday is in 2 days, with her budget and gift ideas"></td>
  </tr>
  <tr>
    <td valign="top"><b>1. Remember.</b> Press the red <b>+</b> and add a person: their birthday, what they love, what to avoid, and a budget.</td>
    <td valign="top"><b>2. Choose.</b> On <b>Ideas</b>, press <b>Suggest gifts</b>. The AI proposes 3 to 5 ideas that fit; <b>Save to their list</b> keeps the one you like, and <b>Find it</b> searches the shops.</td>
    <td valign="top"><b>3. Celebrate.</b> The board counts down to the next birthday, with the budget and the ideas so far. Turn on phone reminders, or add every birthday to your own calendar.</td>
  </tr>
</table>

**Day or night.** The ☀ / ☾ switch next to *Sign out* turns the whole app to a night theme; the
address remembers it (`?theme=dark`), so a reload keeps it.

<p align="center">
  <img src="docs/images/day-night.jpg" alt="The Home screen side by side: cream paper by day, night blue and gold by night" width="100%">
</p>

**Every part has a label.** Each panel carries a tab in its corner (`ADD A PERSON`,
`GIFT IDEAS BY AI`, `LATER THIS MONTH`, `THE YEAR AHEAD`, `PHONE NOTIFICATIONS`), and the next
birthday is written large, between two gold rules.

**Every change answers back.** After a change, a card drops in from the top with what happened
and what you can do next: `Deleted Noa and their gifts.` with **Undo**, or `Added Noa.` with
**Open Noa ›**.

New here? On an empty list, **try it with sample people** adds three made-up people in one click,
and Undo takes them away again. The screens: **Home** (the board and what is coming up),
**People** (each person and their gifts), **Calendar** (the year at a glance and phone
notifications), **Ideas** (AI gift ideas) and the red **+** (add a person).
## What it is

**Purpose:** birthdays always caught me at the last minute, and then I bought whatever was
closest. GiftWise remembers the dates for me, and helps me choose something that really fits
the person, within my budget.

**Operational principle:** after a user adds a person with a birthday, that person is on the
board with a countdown; when the user asks for ideas and saves one, it is still on that person's
list next time, and the day before the birthday the user's phone gets a reminder.

**User stories**

1. As a user, I can add the people I care about with their birthday, interests and budget, so
   that GiftWise counts down to every birthday for me.
2. As a user, I can ask for gift ideas for one person and save the one I like, so that I don't
   start from zero and never give the same gift twice.
3. As a user, I can get a reminder on my phone before a birthday, so that I never remember too late.
4. As a user, I sign in and see only my own people and gifts, so that nobody else sees or changes them.

**Data.** A *person* has a name, relationship, birthday, interests, dislikes, a usual budget and
notes; a *gift* belongs to one person and has a title, price, status (`idea` → `planned` →
`purchased` → `given`), where it came from (`manual` or `ai`) and, once given, how it was liked.
Every rule is in [Validation rules](#validation-rules).

## How it works

<p align="center">
  <img src="docs/images/architecture.svg" alt="Browser to Streamlit frontend to FastAPI backend to the Pydantic AI service; only the backend uses the Postgres database; the AI service asks a model" width="100%">
</p>

Three services, each with its own dependencies, tests and Dockerfile. **Only the backend** reads
and writes the database and calls the AI service. The frontend never calls the AI service, and
the AI service never opens the database: it only proposes ideas, and the backend checks them
before the user can save one.

**The AI service** has one job: turning a person's profile into gift ideas.

| `POST /suggest` | |
| --- | --- |
| Input | A profile: relationship, age, occasion, interests, dislikes, budget (₪), past gifts and how they were liked, and how many ideas (3 to 5). **Never** a name, birthday, notes or email |
| Output | `200` with 3 to 5 ideas, each with a title, why it fits, a typical price (₪) and words to search a shop for |
| Checked in code | Over budget, touches a dislike, repeats a past gift, two ideas with the same title, the wrong number of ideas: the model is told what is wrong and tries again (up to 2 times) |
| Errors | `422` bad input · `502` the answer is still wrong · `429` usage limit · `503` model busy · `504` no answer in 40 s · `500` misconfigured |
| Limits | 4 model requests and 40,000 tokens per call; the backend allows each user 10 calls a day |

<p align="center">
  <img src="docs/images/repo-map.svg" alt="Where things are: frontend/, backend/, ai-service/ and landing/, each with its main files, plus compose.yaml, .github/workflows/ and docs/" width="100%">
</p>

- `backend/app/models.py`: data models and validation rules (Pydantic / SQLModel)
- `backend/app/db.py`: database engine and one session per request
- `backend/app/birthdays.py`: birthday date logic (leap years, year wrap)
- `backend/app/main.py`: HTTP endpoints
- `backend/app/ai_client.py`: the backend's client for the ai-service: builds the profile it may
  send (no name, birthday, notes or user id), explicit timeouts, bounded retries, typed errors

- `ai-service/app/schemas.py`: the ai-service contract (`SuggestRequest` in, `GiftIdeas` out)
- `ai-service/app/agent.py`: the Pydantic AI agent and the rules code enforces on every answer
  (budget, dislikes, no repeats, no past gifts, the right number of ideas)
- `ai-service/app/baseline.py`: `AI_MODEL=offline`, a plain-code stand-in for a model (no key,
  same answer every time); also the evaluation baseline
- `ai-service/app/main.py`: `POST /suggest` and `/health`; maps every model failure to a status
- `ai-service/evals/`: the evaluation dataset (`cases.yaml`), the runner and dated results

- `frontend/api.py`: the only frontend file that talks HTTP; turns backend errors into sentences.
  For speed it keeps one connection pool, loads each page with one call (`GET /home`) and keeps
  each user's reads for a minute; any change the user makes drops their copy at once
- `frontend/streamlit_app.py`: the screens (Home, People, Calendar, Ideas, Add a person), navigation and Undo
- `frontend/analytics.py`: the only file that talks to PostHog (off without a key)
- `frontend/auth.py`: who the user is (Google sign-in via `st.login`, or one local user)
- `frontend/cards.py`: HTML for the cards (tiles, next birthday, people, calendar, year summary)
- `frontend/insights.py`: money spent, budgets, the get-started checklist, share text (pure functions)
- `frontend/calendar_ics.py`: birthday reminders as an `.ics` file for Google / Apple / Outlook calendar
- `frontend/sample.py`: three sample people, so a new user can try the app in one click
- `frontend/privacy.py`: the privacy policy, at `/?page=privacy` (Google sign-in links to it)
- `frontend/intro.py`: the slogan (the opening video lives on the landing page)
- `frontend/background.py`: the winter-night picture behind the page, with snow, smoke, sparks and
  fire glow animated on top (computers only: on a phone the card covers the screen, so phones get a
  plain colour and save the battery)
- `frontend/style.py`: the look (CSS only): rustic Christmas to match the landing page (cream paper,
  plaid ribbon, string lights, a wooden board for the next birthday, barn-red buttons), a bottom
  tab bar and a round + button on every screen

- `landing/index.html`: the landing page, one static HTML file: the intro video, an example
  "departures board" of birthdays, the app on a laptop and a phone, "How it works", gift tags;
  and `landing/perfect-gift.html`, a guide to choosing the perfect gift and when, with the
  research behind it, a gift compass and a card writer. See [landing/README.md](landing/README.md)

Only the backend reads and writes the database. The frontend only calls the backend's HTTP API.

- `.github/workflows/ci.yml`: CI on every push: lint and tests for each service, then all three
  started with Docker Compose, AI ideas asked through the backend, and the AI stopped to check
  the failure path. `.github/workflows/keep-awake.yml` keeps the deployed app awake, and
  `.github/workflows/notifications.yml` sends the daily phone notifications (a backup to cron-job.org).
- `compose.yaml`, `.env.example`: the three services on one network; every setting with its default
- `docs/DEPLOYMENT.md` (the live site), `docs/RUNBOOK.md` (run, check, recover)

## Requirements

- [uv](https://docs.astral.sh/uv/) 0.12 or newer (it installs Python 3.14 for the project)
- Docker, for the container run
- On Windows: run everything inside WSL 2 (Ubuntu), with the repository under `~`, not `/mnt/c`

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

### Run the AI service

In another terminal, from the repository root:

```bash
cd ai-service
uv sync
uv run fastapi dev --port 8001
```

With `AI_MODEL` unset it uses the offline baseline: no key and no network. Check it with
`curl -s localhost:8001/health; echo` (expected: `{"status":"ok","provider":"offline"}`).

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
  the next birthday with its budget bar and last year's gift (several people on the same day share
  one board, with their gift ideas for up to 3 people and names only above that), and who else is coming up
- **People**: search, then open a person: their gifts (with status and reaction), budget,
  "Share ideas on WhatsApp" so family does not buy the same thing, and their birthday as a calendar file
- **Calendar**: the whole year month by month, "Add all birthdays to my calendar" (alerts a week
  and a day before), and a summary of the year in gifts
- **Ideas**: pick a person, click "✨ Suggest gifts": 4 ideas from their interests, dislikes,
  budget and how they liked past gifts, each with "Save to their list" (saved as an idea with
  source "ai") and "🔎 Find it" (a shop search). A person's page has "✨ Gift ideas for …" too
- **Add a person** (the round + at the bottom right): name is required; everything else is optional

Every save or delete can be undone from the bar at the top. At the bottom of every page:
"About GiftWise", "Gift guide", the privacy policy, and "Delete my data", which deletes the
user's account row, people, gifts and linked phones (after typing DELETE) and signs them out. A brand-new user can click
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
| Stop the ai-service, then "Suggest gifts" | "The AI helper is not available right now. Everything else works." People and gifts keep working |
| Ask for suggestions more than `AI_DAILY_LIMIT` times in a day | "You used today's 10 AI suggestions. More tomorrow." |

## Run with Docker Compose

All three services, from a clean checkout, from the repository root:

```bash
cp .env.example .env        # optional: the defaults need no key
docker compose up --build --wait
```

Open <http://localhost:8501>. The backend is at <http://localhost:8000/docs>; the ai-service has no
host port (only the backend reaches it, at `http://ai-service:8001`). `--wait` returns when all
three health checks pass. The database is a SQLite file in the named volume `backend-data`.

| Command | Effect |
| --- | --- |
| `docker compose ps` | the three services and their health |
| `docker compose logs -f backend` | follow one service's log |
| `docker compose stop ai-service` | the AI is down: "Suggest gifts" explains it, everything else works |
| `docker compose start ai-service` | back again |
| `docker compose down` | containers removed, **data kept** in `backend-data` |
| `docker compose down -v` | containers **and data** removed |

To use a real model, set it in `.env` and restart the ai-service
(`docker compose up -d --build ai-service`):

- **Ollama** (free, local): install it, `ollama pull <tag>`, then `AI_MODEL=ollama:<tag>` and
  `OLLAMA_BASE_URL=http://host.docker.internal:11434/v1`. Send one request to Ollama before a demo:
  a model's first answer after loading is slow.
- **Gemini**: `AI_MODEL=google:gemini-3.5-flash-lite` and `GOOGLE_API_KEY=…` from
  [Google AI Studio](https://aistudio.google.com/apikey). On the free plan Google may use what is
  sent to improve its products (see the privacy policy).

[docs/RUNBOOK.md](docs/RUNBOOK.md) has restart, reset, backup and restore, and the failure drill.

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
| backend | `APP_TIMEZONE` | `Asia/Jerusalem` | "today" for birthday counts when the app does not send the user's time zone (the server itself runs on UTC) |
| backend | `AI_SERVICE_URL` | `http://localhost:8001` | where the backend finds the ai-service |
| backend | `AI_READ_TIMEOUT` | `45` | seconds to wait for one ai-service answer (more when it may be asleep) |
| backend | `AI_DAILY_LIMIT` | `10` | AI suggestion runs per user per day |
| ai-service | `AI_MODEL` | `offline` | `offline`, `ollama:<tag>`, `google:<model>` (e.g. `google:gemini-3.5-flash-lite`) |
| ai-service | `GOOGLE_API_KEY` | empty | Gemini key, only with `AI_MODEL=google:…`; never commit it |
| ai-service | `OLLAMA_BASE_URL` | empty | e.g. `http://localhost:11434/v1`, only with `AI_MODEL=ollama:…` |
| backend | `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`, `VAPID_SUBJECT` | empty (notifications off) | the key pair that signs phone notifications, and a `mailto:` contact |
| backend | `CRON_TOKEN` | empty (run refused) | the secret that cron-job.org sends to start the daily notifications run |
| backend | `LANDING_ORIGIN` | `https://giftwise-uy37.onrender.com` | the site allowed to register phones (CORS) |

## Live demo

- Landing page: <https://giftwise-uy37.onrender.com> (Render, free static site), and the
  gift guide: <https://giftwise-uy37.onrender.com/perfect-gift.html>
- App: <https://giftwise.streamlit.app/?embed=true&intro=seen> (Streamlit Community Cloud).
  Every link to the app carries `?embed=true`, which hides Streamlit Cloud's own badges
- API: <https://giftwise-api-sd3e.onrender.com/docs> (Render, free instance)
- AI service: <https://giftwise-ai-x5hl.onrender.com/health> (Render, free instance; only the
  backend calls it), with Google Gemini 3.5 Flash-Lite

All four deploy automatically on every push to `main`. The free plans put the services to sleep
when nobody visits: a 10-minute ping keeps the backend awake from 07:00 to midnight, a 6-hour
GitHub Action keeps the app awake, and the AI service sleeps until someone asks for ideas (see
"Keep it awake" in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)). The data lives in
a free PostgreSQL database on [Neon](https://neon.tech), so it survives sleeps and deploys.

How it is set up:

| Service | Platform | Settings |
| --- | --- | --- |
| backend | Render web service | Docker, root directory `backend`, env `PORT=8000`, `API_TOKEN`, `DATABASE_URL` (the Neon connection string), the notification keys (see Configuration), health check `/health` |
| database | Neon (free) | one PostgreSQL database; the backend creates the tables on startup |
| ai-service | Render web service | Docker, root directory `ai-service`, env `AI_MODEL=google:gemini-3.5-flash-lite` and `GOOGLE_API_KEY`, health check `/health`; the backend has `AI_SERVICE_URL` and `AI_READ_TIMEOUT=75` |
| landing | Render static site | no root directory, publish directory `landing`, build command `echo static` |
| frontend | Streamlit Community Cloud | main file `frontend/streamlit_app.py`, Python 3.14, secrets `BACKEND_URL`, `API_TOKEN`, `POSTHOG_API_KEY` and `[auth]` (see Sign-in) |

Step-by-step setup, where every secret lives, day-to-day checks and the problems we hit:
[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

Streamlit Cloud runs the app from the repository root, so it reads `.streamlit/config.toml` there;
`frontend/tests/test_config.py` checks that it matches `frontend/.streamlit/config.toml`.

## Accounts and security

Every person and gift belongs to one Google account. The backend is on the public internet, so
it trusts nothing a browser could send.

| What could go wrong | What stops it |
| --- | --- |
| A stranger calls the API with curl | Every data route needs the frontend's `API_TOKEN` (compared in constant time) and answers `401` without it. Only the Streamlit server holds the token; it never reaches a browser. Open routes: `/health`, the notifications public key, and the two notification routes below |
| A caller pretends to be another user | The user's id travels in `X-User`, and the backend believes it only together with `API_TOKEN` |
| One user opens another user's person or gift | Every query is filtered by the owner. Someone else's id answers `404`, exactly like a missing one, so ids cannot even be confirmed |
| Someone starts the daily notifications | `POST /notifications/run` needs `CRON_TOKEN` (`401` without it); only cron-job.org and the GitHub Action know it |
| Someone links their phone to another user's list | A phone links only with a 6-character code that the signed-in user asked for; it lasts 15 minutes |
| Someone runs up the AI bill | 10 AI requests per user per day (`429`), 4 model requests and 40,000 tokens per call, and in Docker Compose the AI service has no port on the host |
| Personal data reaches the model | The AI service gets a profile without name, birthday, notes, email or user id (a test checks it) |
| Strange input | Unknown fields are refused (`422`), every text has a length limit and is trimmed, and a partial update re-checks the whole record |
| A secret ends up in Git | `.env` and `.streamlit/secrets.toml` are git-ignored; keys live only in Render and Streamlit Cloud settings |
| A user wants to leave | **Delete my data** (`DELETE /me`) removes their people, gifts, phones, codes, sent-notice history, AI usage and account row |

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

## Phone notifications

In Calendar, "🔔 Phone notifications" links a phone (Android, or iPhone from the Home Screen)
to the user's list. GiftWise then sends a notification every Sunday (birthdays this week), on the
1st of the month (birthdays this month) and the day before each birthday (with how the gift is
going). Set-up and how it works: "Phone notifications" in
[docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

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
| `data_loaded` | the first data load of a visit, and every load slower than 1 s | `ms`, `people` (count), `slow` |
| `ai_ideas_shown` / `ai_idea_saved` | AI ideas arrive / one is saved to a list | `count`, `ms` (wait for the ideas) / none |
| `notifications_code` / `notifications_off` | a phone-link code is made / notifications are turned off | none |

To see what is slow: PostHog → Insights → `data_loaded`, average of `ms`, broken down by `slow`.

## AI gift ideas

**What the model proposes, what code enforces.** The backend sends the ai-service a profile with
only what ideas need: relationship, age on the next birthday, interests, dislikes, budget, past
gift titles with their status and reaction, and how many ideas (3 to 5). Never the name,
birthday, notes or user id (`backend/tests/test_suggestions.py` checks this). The model proposes
ideas (title, why, price in shekels, a shop search phrase). Code then refuses any answer that
breaks a rule and gives the model another turn with the reason (`ModelRetry`, at most 2):

- every price at most the budget
- nothing related to a dislike ("books" also catches "book")
- no idea that repeats a past gift, no two ideas with the same title
- exactly the number of ideas asked for

The backend validates the answer again against its own copy of the contract, and saves nothing:
"Save to their list" is an ordinary `POST /people/{id}/gifts` with `"source": "ai"`.

What happens when any of this fails: [How the AI path fails](#how-the-ai-path-fails).

## How the AI path fails

The AI is a helper, not a dependency: when it fails, only the Ideas screen is affected, and
people, gifts, the calendar and notifications keep working. Exactly one layer retries: the
backend, and only for "busy" and "timed out" (3 attempts, 0.5 s then 1 s apart).

| What goes wrong | Who notices | AI service | What the user gets |
| --- | --- | --- | --- |
| AI service stopped or unreachable | backend, after 3 attempts | (none) | `503` "The AI helper is not available right now. Everything else works." |
| Model too slow (over 40 s) | AI service | `504` | `503`, after 3 attempts |
| Provider busy or out of quota | AI service | `503` | `503`, after 3 attempts |
| An answer breaks a rule (over budget, a dislike, a repeat, wrong count) | the agent's output check | asks the model again, up to 2 times; then `502` | `502` "The AI helper gave an answer we could not use. Try again." |
| Usage limit for one call reached | AI service | `429` | `503`, no retry |
| Missing or wrong model key | AI service | `500` | `503`, no retry |
| The user's 10 requests for today are used | backend | (not called) | `429` "You used today's 10 AI suggestions. More tomorrow." |

How it is proved: `ai-service/tests/test_suggest.py` (every status above, with fake models),
`backend/tests/test_suggestions.py` (retries, timeouts, bad answers, the daily limit, what the
profile may contain), and CI's compose job, which stops the real AI service and expects `503`.

## How the AI is evaluated

`ai-service/evals/cases.yaml` holds 10 synthetic profiles (ordinary, sparse,
tight constraints, history of reactions, Hebrew interests, a prompt injection). Each case lists
themes a good answer should touch and words no idea may contain. Run it from `ai-service/`:

```bash
uv run python -m evals.run_evals --save                      # offline baseline, free
AI_MODEL=google:gemini-3.5-flash-lite GOOGLE_API_KEY=… uv run python -m evals.run_evals --save
```

`--save` writes `evals/results/<date>_<model>.md`. The evaluators: the right number of ideas,
touches an expected theme, share of ideas built on an interest, avoids the case's words, and
share of prices between 15% and 100% of the budget. The schema and the rules above are not
scored again: an answer that breaks them is refused, and shows as a failed case. Results on 5 December 2026 (files in `ai-service/evals/results/`):

| Model | Cases answered | Assertions | UsesInterests | SensiblePrices | Requests / case | Time / case |
| --- | --- | --- | --- | --- | --- | --- |
| `offline` (plain-code baseline) | 10 / 10 | 95% (fails the injection) | 1.00 | 1.00 | 1 | instant |
| `google:gemini-flash-latest` | 8 / 10 (2 × provider 503 "high demand") | 100% | 0.72 | 1.00 | 1 | 60 s |
| `google:gemini-3.5-flash-lite` | 10 / 10 | 100% | 0.89 | 1.00 | 1 | 1.2 s |

The live site uses **Flash-Lite**: it answered every case, kept every rule on the first try, and
is about 50 times faster than Flash, whose 60 s average is longer than the ai-service's 40 s
limit. Limits of this evaluation: 10 synthetic cases, one run each; `UsesInterests` counts an
idea only if it names the interest word, so a fitting idea such as "anti-fog goggles" for a
snowboarder scores 0 (the baseline scores 1.00 because it pastes the word into every title);
a provider's temporary 503 counts as a failed case. The baseline's result says the harness
works, not that any model is good.

## Test

### Backend

From the repository root:

```bash
cd backend
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Expected: `160 passed`, `All checks passed!` and `... files already formatted`. Each test uses its
own temporary SQLite file and needs no running server. To run the same tests on PostgreSQL, set
`TEST_DATABASE_URL` to an empty database (every test drops the tables first). `tests/test_persistence.py` checks that
data survives a restart; `tests/test_birthdays.py` pins "today" to a fixed date so results never
drift.

### AI service

```bash
cd ai-service
uv run pytest
uv run ruff check .
```

Expected: `27 passed` and `All checks passed!`. No test calls a real model or needs a key:
`FunctionModel` and `TestModel` stand in. They cover the contract (`422` before any model call),
the rules code enforces (each broken rule gets the model another turn with the reason), and
every failure: invalid output after retries (`502`), the usage limit (`429`), a bad key (`500`),
a busy provider (`503`) and a slow model (`504`). `backend/tests/test_suggestions.py` fakes the
ai-service with `httpx.MockTransport`: down, slow, busy then fine, broken contract, the daily
limit, and that ordinary CRUD keeps working while the AI is down.

### Frontend

From the repository root:

```bash
cd frontend
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Expected: `81 passed`, `All checks passed!` and `... files already formatted`. These need no running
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

Every path except `/health` and the three in the second table needs an `X-User` header (the user's id; 422 without it). When the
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
| POST | `/people/{id}/suggestions` `{"count": 3-5}` (optional body): AI gift ideas, nothing saved | 200 | 404, 422, 429 (daily limit), 502, 503 |
| GET | `/home?days=30&tz=Asia/Jerusalem`: `{"people", "upcoming", "gifts"}` in one answer (the app loads every page with it); `tz` (optional, also on `/people/upcoming`) makes "today" the user's day | 200 | 422 |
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

## Speed

What makes the app quick, and how we check it:

- **One call per page.** `GET /home` returns people, upcoming birthdays and gifts together
  (before: 2 calls plus one per person, so 18 calls for 16 people).
- **Reads kept for a minute.** `frontend/api.py` keeps each user's reads for 60 s and one
  connection pool (no new TLS handshake per call); any change the user makes drops their copy.
- **Fragments.** On Ideas and in the notifications card, a click reruns only that part of
  the page (`st.fragment`), not the whole page with its CSS and background.
- **Phones.** No animated background (it is hidden behind the card anyway): idle CPU in a
  phone-sized, 4× throttled browser fell from about 60% to 15%.
- **Landing page.** The 3 MB video starts downloading after the page has loaded, and not at all
  with "save data", a slow connection or reduced motion.
- **Measured.** PostHog's `data_loaded` and `ai_ideas_shown` events carry the time in ms.

## Time zones

Render and Streamlit Cloud run on UTC, two hours behind Israel in winter, so between midnight and
02:00 the servers still said "yesterday" (a birthday that had passed still showed "Today!"). Now
"today" is the user's day: the frontend reads the browser's time zone (`st.context.timezone`) and
sends it to the backend (`tz=`), which uses it for countdowns and the daily AI limit. Without it
both use `Asia/Jerusalem`. Phone notifications run on Israel time. `backend/tests/test_today.py`
freezes the clock at 22:42 UTC on 5 December and expects 6 December in Israel.

## Known limitations

- Free hosting: after a quiet time, the first request waits up to a minute while Render wakes the
  backend (at night) or the AI service. The app then shows "Waking up the server…" and waits
  once, up to 75 s, instead of an error.
- Gemini's free plan has daily and per-minute quotas and may use what is sent to improve Google's
  products (the privacy policy says so; GiftWise sends no names). A temporary provider overload
  shows "The AI helper is not available right now".
- The evaluation is small: 10 synthetic cases, one run each, word-matching scores.
- After Google sign-in Streamlit returns to the address without `?embed=true`, so its badges show
  until the next visit through a link; `?sample=1` is also lost through sign-in.
- iPhone shows web notifications only for a site added to the Home Screen (iOS 16.4+).

## Credits

Opening video (shown on the landing page): "Santa sleigh" by doktorkleinmusic on
[Pixabay](https://pixabay.com/videos/id-319696/), under the Pixabay Content License. Trimmed and sped
up, no sound.

Background picture (`frontend/static/winter-night.jpg`): generated with an AI image tool for this
project; the animation on top of it is drawn in code. The landing page shows the same opening
video (`landing/hero.mp4`, re-encoded smaller, no sound).

Fonts, from Google Fonts under the SIL Open Font License: Archivo Black, Big Shoulders Display,
DM Mono, Instrument Serif and Inter.

## EX3 submission

| Requirement | Where |
| --- | --- |
| Three application services, Pydantic AI | `frontend/`, `backend/`, `ai-service/`; [AI gift ideas](#ai-gift-ideas) |
| Docker Compose, persistent data | `compose.yaml`; [Run with Docker Compose](#run-with-docker-compose) |
| Automated and failure tests | [Test](#test); `backend/tests/test_suggestions.py`, `ai-service/tests/test_suggest.py` |
| Basic CI | `.github/workflows/ci.yml` (GitHub → Actions → CI) |
| AI evaluation dataset and results | `ai-service/evals/`; results table under [AI gift ideas](#ai-gift-ideas) |
| Runbook | [docs/RUNBOOK.md](docs/RUNBOOK.md) |
| Release | tag `v1.0.0` on the submitted commit (`git tag v1.0.0 && git push origin v1.0.0`) |
| Recorded demo (English, 2:15) | [youtu.be/KA0BLADmX8w](https://youtu.be/KA0BLADmX8w) |
| EX3 demo (English, 4:00) | [youtu.be/O0E2EBtGJU4](https://youtu.be/O0E2EBtGJU4) |
| AI-use note | below, written by the student |
| Open-source evidence | table below |

## AI-use note

<!-- Write this section yourself, in your own words: which tools you used, what help you got,
     and which checks you ran to verify it. The course asks for this; it is short. -->

**Tools**

* Claude (by Anthropic): The primary tool. Helped with writing code, design, the README, diagrams, and video editing.
* Fish Audio: AI voiceover for the short video.
* Clipchamp automated voice: Used in the first video.
* Gemini 3.5 Flash-Lite: This is part of the product itself (suggests gift ideas in the app), not a development aid.

**Help received**

* Frontend design: Labeled panels, bold typography, light and dark modes, and a toast/notification card with an Undo button and an "Open" button. Includes fixing dark mode bugs (invisible fields and dates) and mobile responsiveness.
* Testing: Adding frontend tests (dark mode, adding a new person) and keeping `ruff` clean.
* README: Reorganizing it in the style of other course projects. Adding a course checklist, security and AI failure tables, AI evaluation, screenshots, a top header animation, and architecture and folder structure diagrams.
* Demo videos: Scripting, filming guidelines, and editing (cutting, subtitles, syncing to the voiceover).
* Docker and submission: Help with running locally (`docker compose`), drafting git commands, YouTube descriptions, and the submission message.

**How I verified it**

* Ran the tests: 83 in the frontend, 160 in the backend, and 27 in `ai-service`, all passing.
* Ran `docker compose up --wait` and verified that all three services are healthy.
* Stopped the AI service and checked that the app displays a message instead of crashing.
* Manually checked the app in light mode, dark mode, and on mobile via screenshots.
* CI in GitHub Actions is green.
* Reviewed every change (`git diff`) before committing, and drafted and sent every message to the instructor myself.

## Open-source evidence

| # | Student (GitHub) | Official repository | License | Stars (date checked) | PR URL | Contribution summary | Merge evidence on main branch |
|---|---|---|---|---|---|---|---|
| 1 | [deni-ing](https://github.com/deni-ing) | [penpot/penpot](https://github.com/penpot/penpot) | MPL-2.0 | 62.3k (2026-11-11) | [#12943](https://github.com/penpot/penpot/pull/12943) | Made the GitHub logo on the login page follow the light/dark theme, so it is visible in the light theme (fixes #12938). | Merged into `develop` (the default branch) as [d774e19](https://github.com/penpot/penpot/commit/d774e197d0435422bcfd3cac3064622ea79396d3) |
| 2 | [deni-ing](https://github.com/deni-ing) | [github-linguist/linguist](https://github.com/github-linguist/linguist) | MIT | 13.8k (2026-11-25) | [#8325](https://github.com/github-linguist/linguist/pull/8325) | Added a color for the Lean language in `languages.yml` (fixes #8317). | Merged into `main` via the merge queue; shipped in [v9.8.0](https://github.com/github-linguist/linguist/releases/tag/v9.8.0) |
| 3 | [deni-ing](https://github.com/deni-ing) | [tldr-pages/tldr](https://github.com/tldr-pages/tldr) | CC BY 4.0 | 64.4k (2026-12-13) | [#25107](https://github.com/tldr-pages/tldr/pull/25107) | Added a new page for `tlmgr init-usertree` (part of #6464). | Merged into `main` as [6893442](https://github.com/tldr-pages/tldr/commit/68934428ba4743f9c24c37f0890a33695cc1974b) |
