# Deployment and operations

How the live GiftWise runs, how to set it up again from nothing, and what to do when
something breaks. No secret values are written here: only their names and where they live.

## What runs where

```text
browser ──▶ Streamlit Community Cloud ──HTTPS──▶ Render (Docker) ──▶ Neon PostgreSQL
            giftwise.streamlit.app               giftwise-api-sd3e     project "giftwise"
                 │                                .onrender.com         AWS US East 2 (Ohio)
                 │                                     │
                 │                                     └──HTTPS──▶ Render (Docker): giftwise-ai ──▶ Google Gemini
                 ├──▶ Google sign-in (OAuth)
                 └──▶ PostHog (usage events, no personal data)

browser ──▶ Render static site ──links──▶ the app
            giftwise-uy37.onrender.com (the landing page, landing/)
```

| Part | Service (free plan) | Deploys from | Notes |
| --- | --- | --- | --- |
| Landing page | Render static site | `deni-ing/giftwise`, branch `main` | no root directory, publish directory `landing`, build command `echo static`; does not sleep |
| Frontend | Streamlit Community Cloud | `deni-ing/giftwise`, branch `main` | main file `frontend/streamlit_app.py`, Python 3.14 |
| Backend | Render web service | `deni-ing/giftwise`, branch `main` | Docker, root directory `backend`, region Ohio, health check `/health` |
| AI service | Render web service | `deni-ing/giftwise`, branch `main` | Docker, root directory `ai-service`, region Ohio, health check `/health`; sleeps when idle |
| Database | Neon | | PostgreSQL, the backend creates the tables on startup |
| Sign-in | Google Cloud project "GiftWise" | | OAuth client "Web application", app published (In production) |
| Analytics | PostHog (US) | | events listed in the README |

Code goes to two GitHub repositories at once: the course repository
`EASS-PART-A-2026-X/giftwise` (for grading) and the mirror `deni-ing/giftwise` (the
services deploy from it, since the course organization cannot be connected to them).
`origin` has both as push URLs, so one `git push origin main` updates both:

```bash
git remote set-url --add --push origin https://github.com/EASS-PART-A-2026-X/giftwise.git
git remote set-url --add --push origin https://github.com/deni-ing/giftwise.git
git remote -v   # two (push) lines
```

A push to `main` redeploys both Render and Streamlit within a few minutes. Other branches
deploy nothing.

Every link to the app (landing page, gift guide, phone notifications, the app's own links) uses
`https://giftwise.streamlit.app/?embed=true&intro=seen`. `embed=true` makes Streamlit Cloud
hide its own badges (the red "Hosted with Streamlit" crown and the creator's picture); app CSS
cannot hide them, because they sit outside the app's frame. A Home Screen icon must be added
from that address too.

## Secrets and settings

| Name | Where | What |
| --- | --- | --- |
| `PORT` | Render | `8000` |
| `DATABASE_URL` | Render | Neon connection string (`postgresql://…?sslmode=require`) |
| `API_TOKEN` | Render **and** Streamlit | the same random value on both; the backend answers only callers that send it |
| `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY` | Render | the key pair that signs phone notifications (see "Phone notifications") |
| `VAPID_SUBJECT` | Render | `mailto:` + a contact email; push services use it if something goes wrong |
| `CRON_TOKEN` | Render and cron-job.org | random value; only a caller that sends it can start the daily notifications run |
| `LANDING_ORIGIN` | Render (optional) | `https://giftwise-uy37.onrender.com` (the default): the site allowed to register phones |
| `AI_SERVICE_URL` | Render (backend) | the AI service's address, e.g. `https://giftwise-ai-xxxx.onrender.com` |
| `AI_READ_TIMEOUT` | Render (backend) | `75`: the AI service may need up to a minute to wake |
| `AI_DAILY_LIMIT` | Render (backend) | AI suggestion runs per user per day (default `10`) |
| `AI_MODEL` | Render (AI service) | `google:gemini-3.5-flash-lite` |
| `GOOGLE_API_KEY` | Render (AI service) | the Gemini key from Google AI Studio |
| `BACKEND_URL` | Streamlit | `https://giftwise-api-sd3e.onrender.com` |
| `POSTHOG_API_KEY`, `POSTHOG_HOST` | Streamlit | PostHog project key and `https://us.i.posthog.com` |
| `[auth]` table | Streamlit | `redirect_uri`, `cookie_secret`, `client_id`, `client_secret`, `server_metadata_url` |

Rules that matter:

- In Streamlit secrets, all top-level keys come **before** the `[auth]` line. Anything after
  `[auth]` belongs to it.
- `redirect_uri` in Streamlit Cloud is `https://giftwise.streamlit.app/oauth2callback`; the
  local `.streamlit/secrets.toml` uses `http://localhost:8501/oauth2callback`.
- After changing Streamlit secrets, **Reboot** the app (Manage app → ⋮ → Reboot app).
- Make a random value with `python3 -c "import secrets; print(secrets.token_urlsafe(32))"`.
- Secrets never go into git. `.streamlit/secrets.toml` and `.env` are in `.gitignore`.
  A secret that was shown anywhere (a screenshot, a chat) is rotated.

## Set it up from nothing

1. **Neon**: sign up at <https://neon.tech>, create project `giftwise` in AWS US East 2
   (Ohio) with only "Postgres database" on. Connect → copy the connection string.
2. **Render**: New → Web Service → the mirror repository, branch `main`, runtime Docker,
   root directory `backend`, free instance, region Ohio. Environment: `PORT`,
   `DATABASE_URL`, `API_TOKEN`. Health check path `/health`.
3. **Google Cloud** (<https://console.cloud.google.com>), project "GiftWise":
   - Google Auth Platform → Branding: app name, support email, home page
     `https://giftwise.streamlit.app`, privacy policy
     `https://giftwise.streamlit.app/?page=privacy`, authorized domain
     `giftwise.streamlit.app`, developer contact. No logo (a logo requires verification).
   - Clients → Create client → Web application, redirect URIs
     `https://giftwise.streamlit.app/oauth2callback` and
     `http://localhost:8501/oauth2callback`.
   - Audience → Publish app. Only name, email and profile are requested, so Google does not
     require app verification; anyone with a Google account can sign in.
4. **Streamlit Community Cloud**: Create app → the mirror repository, branch `main`, main
   file `frontend/streamlit_app.py`, Python 3.14, custom URL `giftwise`. Settings → Secrets as
   in the table above, then Reboot.
5. **PostHog**: create a project, copy its API key into the Streamlit secrets.
6. **Landing page**: Render → New → Static Site → the mirror repository, branch `main`.
   Root Directory empty, Build Command `echo static`, Publish Directory `landing`. If its
   address changes, update `LANDING_URL` in `frontend/streamlit_app.py` (`GUIDE_URL` follows it).

## Check that it works

- <https://giftwise-api-sd3e.onrender.com/health> answers `{"status":"ok"}` (the first call
  after a break can take up to a minute while Render wakes up).
- <https://giftwise.streamlit.app> shows "Sign in with Google"; after signing in, add a person.
- Render → Manual Deploy → Restart service, then reload the app: the person is still there.
- Neon → Tables shows `appuser`, `person`, `gift` and the notification tables, plus the views `users_overview` and `user_birthdays`.
- <https://giftwise.streamlit.app/?page=privacy> opens without signing in.
- <https://giftwise-uy37.onrender.com> shows the landing page with the video; "Try it in 10
  seconds" opens the app, and on an empty list it adds the three sample people.
- In the app, "← GiftWise home" (top) and "About GiftWise" (bottom) open the landing page;
  "Gift guide" (bottom) and the Ideas page open <https://giftwise-uy37.onrender.com/perfect-gift.html>.

## Day-to-day

| I want to | Do this |
| --- | --- |
| ship a change | tests green locally, then `git push origin main` |
| see backend errors | Render → giftwise-api → Logs |
| see frontend errors | the app → Manage app (bottom right) → logs panel |
| see the data | Neon → Tables, or SQL Editor |
| see the users | Neon → Tables → `appuser` (one row per user), or the view `users_overview`: email, name, how many people and birthdays, first and last visit |
| see one user's birthdays | Neon SQL Editor: `select person, relationship, birthday from user_birthdays where user_email = '…' order by birthday;` |
| count sign-ins | PostHog → events `signed_in` |
| delete a user's data | they click "Delete my data" (bottom of every page); by hand: Neon SQL Editor `delete from person where owner = 'google:…'; delete from appuser where id = 'google:…';` (their gifts go too) |
| roll back a bad push | `git revert <commit>` then `git push origin main` |

The app stores no names or emails of users: only Google's account id (`google:<sub>`) as
`owner`. This is also what the privacy policy promises; storing more means updating it first.

## Keep it awake

Two parts fall asleep on the free plans, and each has its own alarm clock:

| Part | Falls asleep after | Kept awake by |
| --- | --- | --- |
| Backend (Render) | 15 minutes without a request; waking takes about a minute | [cron-job.org](https://cron-job.org): a free job that opens `https://giftwise-api-sd3e.onrender.com/health` every 10 minutes |
| App (Streamlit Community Cloud) | 12 hours without a visit | `.github/workflows/keep-awake.yml`: a GitHub Action that opens the app in a real browser every 6 hours (and presses "Yes, get this app back up!" if it fell asleep) |
| AI service (Render) | 15 minutes without a request | nothing, on purpose: it wakes when someone asks for ideas (up to a minute), and keeping it awake would use up the free hours |

The landing page (a static site) and Neon (wakes in about a second) need nothing.

Setting up cron-job.org: sign up, Create cronjob, URL
`https://giftwise-api-sd3e.onrender.com/health` (it also answers `HEAD`, with no body), every 10 minutes **from 07:00 to 23:59 Israel
time** (Custom schedule: hours 7–23), save. Its history should show `200 OK`.

Why not all night: Render gives 750 free hours per workspace per month, shared by all its free
web services. The backend awake around the clock would use about 744 of them, leaving nothing
for the AI service. Awake 17 hours a day it uses about 530, and the AI service (asleep unless
someone asks for ideas, then awake 15 minutes) has the rest. At night the backend sleeps and
the first visitor waits about a minute. Never keep the AI service awake.

The Action runs in the `deni-ing/giftwise` mirror only (the course repository skips it). To try
it by hand: GitHub → the mirror → Actions → "Keep the app awake" → Run workflow.

## Phone notifications

GiftWise sends Web Push notifications: every Sunday (birthdays this week), on the 1st of the
month (birthdays this month) and the day before each birthday (with the gift's status).

How a phone is linked:

1. In the app, Calendar → 🔔 Phone notifications → "Turn on for my phone". The backend makes a
   6-letter code that lasts 15 minutes (`POST /notifications/link`).
2. "Open on this phone" opens `landing/notify.html?code=…`. The page asks for permission,
   subscribes with the VAPID public key and sends the code and the push address to
   `POST /notifications/devices`. The code is the proof; that call needs no `API_TOKEN`.
3. iPhone (iOS 16.4+) shows web notifications only for sites added to the Home Screen. The page
   explains how; the Home Screen app opens `notify.html`, where the code is typed in.

How they are sent: a daily cron-job.org job calls `POST /notifications/run` with
`Authorization: Bearer <CRON_TOKEN>`. The backend takes "today" in Israel time, works out each
user's notices (`backend/app/notifications.py`), sends them with `pywebpush`, and records each
one in `sentnotice`, so calling twice a day never sends twice. Phones that unsubscribed (the push
service answers 404/410) are removed.

Set it up once:

1. Make the key pair on your own computer, from `backend/` (never paste the output anywhere
   but Render):

   ```bash
   uv run python -c "import base64;from cryptography.hazmat.primitives.asymmetric import ec;from cryptography.hazmat.primitives import serialization as s;k=ec.generate_private_key(ec.SECP256R1());b=lambda x:base64.urlsafe_b64encode(x).rstrip(b'=').decode();print('VAPID_PRIVATE_KEY='+b(k.private_numbers().private_value.to_bytes(32,'big')));print('VAPID_PUBLIC_KEY='+b(k.public_key().public_bytes(s.Encoding.X962,s.PublicFormat.UncompressedPoint)))"
   ```

2. Render → giftwise-api → Environment: add `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`,
   `VAPID_SUBJECT` (`mailto:` + your email) and `CRON_TOKEN` (a random value), then save.
3. cron-job.org → Create cronjob: URL `https://giftwise-api-sd3e.onrender.com/notifications/run`,
   every day at 09:00, time zone Asia/Jerusalem. Advanced: request method **POST**, header
   `Authorization` = `Bearer <CRON_TOKEN>`, timeout 30 seconds or more (the 10-minute
   `/health` job keeps the backend awake). The history should show `200 OK` and a body like
   `{"day": "...", "users": 1, "sent": 0, ...}`.

A backup runs the same call: `.github/workflows/notifications.yml` (GitHub Actions, in the
`deni-ing` mirror only) at 07:05 UTC every day, with the repository secret `CRON_TOKEN` (the
same value as on Render; GitHub → Settings → Secrets and variables → Actions). It wakes the
backend first. Both may run on the same day: the backend never sends a notification twice.
Why a backup: on 7–8 December 2026 every scheduled cron-job.org run failed with "output too
large" although a test run of the same URL returned 200 with 15 bytes, and cron-job.org then
disabled the keep-awake job. Check its History now and then; its settings can email you when a
job fails or is disabled.

Changing the VAPID keys turns off every linked phone: each one has to be linked again.

## AI service

Set up once (Render → New → Web Service → the `deni-ing/giftwise` repository):

1. Name `giftwise-ai`, language **Docker**, branch `main`, region **Ohio**, root directory
   `ai-service`, instance type **Free**, health check path `/health`.
2. Environment: `AI_MODEL` = `google:gemini-3.5-flash-lite`, `GOOGLE_API_KEY` = the key from
   [Google AI Studio](https://aistudio.google.com/apikey) (Get API key → Create). Create it.
3. When it is live, copy its address, and in the **backend** service's Environment add
   `AI_SERVICE_URL` = that address and `AI_READ_TIMEOUT` = `75`. Save (the backend redeploys).
4. Check: in the app, Ideas → Suggest gifts. The first one after a quiet time takes up to a
   minute (the AI service wakes up); then a few seconds.

The Gemini free plan has a quota per day and per minute; when it is used up, the app shows "The
AI helper is not available right now". On the free plan, Google may use what is sent to improve
its products; the privacy policy says so, and the backend sends no names. Turning on billing
in Google AI Studio changes that (and charges per use).

## Free-plan limits

- Render sleeps after 15 minutes without requests; waking takes up to a minute. 750 free
  hours a month per workspace, shared by the backend and the AI service (see "Keep it awake").
- Neon scales to zero when idle and wakes in about a second; 1 GB of storage per project.
- Google: unverified apps show no logo on the consent screen.

## Problems we hit, and the fix

| Symptom | Cause | Fix |
| --- | --- | --- |
| After Google sign-in the browser opens `localhost` and fails | Streamlit Cloud secrets still had the local `redirect_uri` | set `redirect_uri` to the `giftwise.streamlit.app` address, Reboot |
| "Access blocked" for some Google accounts | app in Testing, account not a test user | publish the app (Audience → Publish app) |
| Publish app is greyed out | Branding incomplete | add home page and privacy policy links |
| New secrets have no effect | the running app read the old ones | Reboot the app |
| Secrets file fails to load | TOML syntax (a missing quote) | check with `python3 -c "import tomllib; print(list(tomllib.load(open('.streamlit/secrets.toml','rb'))))"` (prints only the key names) |
| "The backend refused this app: API_TOKEN differs…" | different `API_TOKEN` on Render and Streamlit | copy the same value to both, redeploy and Reboot |
| Live data disappeared every ~15 minutes | SQLite file inside Render's container is wiped on sleep | `DATABASE_URL` pointing at Neon |
| Streamlit Cloud cannot see the repository | private repository not authorized | authorize private repositories for Streamlit in GitHub |
| Render cannot see the course repository | not an admin of the course organization | deploy from the `deni-ing` mirror |
| Intro video replayed on every refresh | each refresh is a new Streamlit session | `?intro=seen` in the address after the first play |
| Landing page says "Not Found" | Render served the repository root, which has no `index.html` | Publish Directory `landing` (Root Directory empty), then Manual Deploy |
| Pictures drawn as `<svg>` are missing in the app | `st.html` removes `<svg>` tags (and `target` on links) | draw them as `<img src="data:image/svg+xml,…">`; links to other sites use `st.link_button`, which opens a new tab |
| Intro did not autoplay on phones | the video tag lacked `playsinline` | plain `<video autoplay muted playsinline>` |
