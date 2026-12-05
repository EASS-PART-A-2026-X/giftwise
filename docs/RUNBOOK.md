# GiftWise runbook

Short, practical steps for running, checking and recovering the three services with Docker
Compose. Commands run from the repository root. The live site (Streamlit Cloud, Render, Neon)
is covered in [DEPLOYMENT.md](DEPLOYMENT.md).

## Start from a clean checkout

```bash
git clone <repository URL> giftwise && cd giftwise
cp .env.example .env                 # optional; the defaults need no key
docker compose up --build --wait     # returns when all three health checks pass
docker compose ps                    # three services, each "healthy"
```

Open <http://localhost:8501>. Add a person, open Ideas, click "✨ Suggest gifts".

## Check that it works

| Check | Command | Expected |
| --- | --- | --- |
| backend | `curl -s localhost:8000/health` | `{"status":"ok"}` |
| ai-service (from the backend's network) | `docker compose exec backend python -c "import urllib.request; print(urllib.request.urlopen('http://ai-service:8001/health').read())"` | `{"status":"ok","provider":"offline"}` (or `google`, `ollama`) |
| frontend | `curl -s localhost:8501/_stcore/health` | `ok` |
| the AI path | add a person in the app, then Ideas → Suggest gifts | 4 idea cards |

## Restart, reset, backup, restore, rollback

These are different operations:

| Goal | Command | Data |
| --- | --- | --- |
| **Restart** one service | `docker compose restart backend` | kept |
| Stop everything | `docker compose down` | kept (volume `backend-data`) |
| **Reset** to an empty database | `docker compose down -v && docker compose up --build --wait` | **deleted** |
| **Back up** the database | `docker compose cp backend:/app/data/app.db ./backup-$(date +%F).db` | copied out |
| **Restore** a backup | `docker compose cp ./backup-<date>.db backend:/app/data/app.db && docker compose restart backend` | replaced by the backup |
| **Roll back** the code | `git checkout v1.0.0 && docker compose up --build --wait` | kept (the schema only grows) |

A backup is a copy of the data; a rollback changes the code. Restoring an old backup brings back
old data, and loses everything saved since.

## Failure drill: the AI service is down

1. `docker compose stop ai-service`
2. In the app: Ideas → Suggest gifts. Expected: "The AI helper is not available right now.
   Everything else works." The backend tried 3 times (about 1.5 s), then answered 503.
3. Add a person or a gift: it still works. Only the backend owns the data, and the AI is optional.
4. `docker compose start ai-service`, wait until `docker compose ps` shows it healthy, and try again:
   the ideas come back.

## Switch the model

Edit `.env`, then `docker compose up -d --build ai-service`.

| Model | `.env` | Notes |
| --- | --- | --- |
| Offline baseline | `AI_MODEL=offline` | default; no key; the same answer every time |
| Ollama (local, free) | `AI_MODEL=ollama:<tag>` and `OLLAMA_BASE_URL=http://host.docker.internal:11434/v1` | run `ollama pull <tag>` first; warm it up with one request before a demo |
| Gemini | `AI_MODEL=google:gemini-3.5-flash-lite` and `GOOGLE_API_KEY=…` | free plan: Google may use what is sent; quota per day |

`docker compose exec ai-service env | grep AI_MODEL` shows the model in use (never print the key).

## Common problems

| Symptom | Cause | Fix |
| --- | --- | --- |
| `docker compose up` waits, then the backend is unhealthy | the ai-service did not become healthy (bad image, wrong settings) | `docker compose logs ai-service` |
| "AI helper is not available" with Gemini | wrong or missing `GOOGLE_API_KEY`, or the free quota is used up | check the key in `.env`; `docker compose logs ai-service` shows `status_code=401/403` or `429` |
| "AI helper is not available" with Ollama | Ollama not running, or the model tag is not pulled | `ollama list`; `curl localhost:11434/api/tags` |
| "gave an answer we could not use" | the model broke the rules 3 times in a row | try again; a stronger model; check the case in the evaluation |
| port 8000 or 8501 already in use | a local run is still going | stop it, or set `BACKEND_PORT` / `FRONTEND_PORT` in `.env` |

## Release

1. CI is green for the commit (GitHub → Actions → CI).
2. `cd ai-service && uv run python -m evals.run_evals --save` (and once with the real model), commit
   the new file in `evals/results/`.
3. `git tag v1.0.0 && git push origin v1.0.0`.
