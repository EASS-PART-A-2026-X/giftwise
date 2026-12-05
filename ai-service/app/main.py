"""GiftWise AI service: POST /suggest returns validated gift ideas for one profile.

It never opens a database: the backend calls it and decides what to save.
"""

import asyncio
import logging

from fastapi import FastAPI, HTTPException, status
from pydantic_ai import ModelAPIError, ModelHTTPError, UnexpectedModelBehavior, UsageLimitExceeded

from app.agent import AI_MODEL, LIMITS, prompt_for, suggest_agent
from app.schemas import GiftIdeas, SuggestRequest

logger = logging.getLogger("ai-service")
app = FastAPI(title="GiftWise AI service", version="0.1.0")

# Wall-clock cap per request; below the backend's read timeout so we answer first.
MODEL_TIMEOUT_SECONDS = 40.0


@app.get("/health")
def health() -> dict[str, str]:
    # The provider name only (e.g. "google"), never a key.
    return {"status": "ok", "provider": AI_MODEL.split(":")[0]}


@app.post("/suggest")
async def suggest(profile: SuggestRequest) -> GiftIdeas:
    try:
        async with asyncio.timeout(MODEL_TIMEOUT_SECONDS):
            result = await suggest_agent.run(prompt_for(profile), deps=profile, usage_limits=LIMITS)
    except UsageLimitExceeded as exc:  # 429: our budget signal, never retried
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "AI budget exceeded") from exc
    except UnexpectedModelBehavior as exc:  # still invalid after the agent's retries
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, "AI returned invalid output") from exc
    except ModelHTTPError as exc:  # the provider answered with an error
        logger.warning("model provider error: status_code=%d", exc.status_code)
        if exc.status_code == 429:  # the provider's own quota (e.g. a free tier)
            raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "AI provider busy") from exc
        detail = "AI model misconfigured" if exc.status_code in (401, 403) else "AI provider failed"
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, detail) from exc
    except ModelAPIError as exc:  # no answer at all, e.g. Ollama is not running
        logger.warning("model provider unreachable: %s", exc.model_name)
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "AI provider failed") from exc
    except TimeoutError as exc:
        raise HTTPException(status.HTTP_504_GATEWAY_TIMEOUT, "AI model timed out") from exc
    return result.output
