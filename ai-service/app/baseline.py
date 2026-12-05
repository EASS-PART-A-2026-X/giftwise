"""An offline "model": plain code that builds gift ideas from the profile's interests.

`AI_MODEL=offline` (the default) runs the real agent, validator and service with this
instead of a language model: no key, no network, the same answer every time. It is
also the evaluation baseline, the score a real model has to beat.
"""

import json

from pydantic_ai import ModelMessage, ModelResponse, ToolCallPart
from pydantic_ai.messages import UserPromptPart
from pydantic_ai.models.function import AgentInfo, FunctionModel

from app.rules import mentions, same_title
from app.schemas import SuggestRequest

TEMPLATES = [  # (title, why, typical price)
    ("{i} starter kit", "Everything to enjoy {i} at home.", 180),
    ("{i} workshop", "An experience around {i}, something to remember.", 250),
    ("Book about {i}", "Goes deeper into {i}, which they love.", 90),
    ("{i} accessory", "A small, useful extra for {i}.", 70),
]
GENERIC = [
    ("Experience gift card", "Lets them choose an experience they enjoy.", 200),
    ("Board game", "Fun to share with friends and family.", 150),
    ("Indoor plant", "Brings life to their home and lasts.", 80),
    ("Chocolate gift box", "A sweet treat for the day.", 60),
    ("Photo book", "Memories together, made personal.", 120),
]


def ideas_for(profile: SuggestRequest) -> list[dict]:
    candidates = [
        (t.format(i=i).capitalize(), w.format(i=i), p)
        for t, w, p in TEMPLATES
        for i in profile.interests
    ] + GENERIC
    ideas = []
    for title, why, price in candidates:
        if any(mentions(f"{title} {why}", d) for d in profile.dislikes):
            continue
        if any(same_title(title, t) for t in [g.title for g in profile.past_gifts]):
            continue
        if any(same_title(title, i["title"]) for i in ideas):
            continue
        if profile.budget is not None:
            price = min(price, profile.budget)
        ideas.append({"title": title, "why": why, "price": price, "search": title.lower()})
        if len(ideas) == profile.count:
            break
    return ideas


def _profile(messages: list[ModelMessage]) -> SuggestRequest:
    for message in reversed(messages):
        for part in getattr(message, "parts", []):
            if isinstance(part, UserPromptPart) and isinstance(part.content, str):
                return SuggestRequest.model_validate(json.loads(part.content))
    raise ValueError("no profile in the conversation")


def baseline(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    ideas = ideas_for(_profile(messages))
    return ModelResponse(parts=[ToolCallPart(info.output_tools[0].name, {"ideas": ideas})])


offline_model = FunctionModel(baseline, model_name="offline-baseline")
