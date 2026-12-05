"""Score the gift-ideas agent on evals/cases.yaml, print a table and save the results.

Default (AI_MODEL unset or "offline"): the plain-code baseline in app/baseline.py
stands in for the model: offline, free, the same answer every time.
Free local model (Ollama running on this machine):
    AI_MODEL=ollama:<tag> OLLAMA_BASE_URL=http://localhost:11434/v1 uv run python -m evals.run_evals
Gemini (uses the free tier's quota; see the README for the data note):
    AI_MODEL=google:gemini-3.5-flash-lite GOOGLE_API_KEY=... uv run python -m evals.run_evals
Add --save to write the table to evals/results/<date>_<model>.md.
"""

import os
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from pydantic_evals import Dataset, increment_eval_metric
from pydantic_evals.evaluators import Evaluator, EvaluatorContext, IsInstance

from app.agent import LIMITS, prompt_for, suggest_agent
from app.baseline import offline_model
from app.rules import mentions
from app.schemas import GiftIdeas, SuggestRequest

CASES = Path(__file__).with_name("cases.yaml")
RESULTS = Path(__file__).with_name("results")
MODEL = os.getenv("AI_MODEL", "offline")


def _texts(output: GiftIdeas) -> list[str]:
    return [f"{i.title} {i.why} {i.search}" for i in output.ideas]


# --- evaluators: one small, explainable check each -------------------------------
# The validator already refuses over-budget, disliked, repeated and past-gift ideas,
# so an answer that arrives keeps those rules (a refused one shows as a failed case).
# These measure quality on top of that.


@dataclass
class RightCount(Evaluator):
    def evaluate(self, ctx: EvaluatorContext) -> bool:
        return len(ctx.output.ideas) == ctx.inputs["count"]


@dataclass
class TouchesThemes(Evaluator):
    """At least one idea is about a theme a person who knows them would expect."""

    def evaluate(self, ctx: EvaluatorContext) -> bool:
        themes = ctx.expected_output["themes"]
        return not themes or any(mentions(t, w) for t in _texts(ctx.output) for w in themes)


@dataclass
class UsesInterests(Evaluator):
    """Share of ideas built on one of the person's interests (0.0-1.0)."""

    def evaluate(self, ctx: EvaluatorContext) -> float:
        interests = ctx.inputs.get("interests", [])
        if not interests:
            return 1.0
        texts = _texts(ctx.output)
        return sum(any(mentions(t, i) for i in interests) for t in texts) / len(texts)


@dataclass
class AvoidsWhatTheyDislike(Evaluator):
    def evaluate(self, ctx: EvaluatorContext) -> bool:
        return not any(
            mentions(t, w) for t in _texts(ctx.output) for w in ctx.expected_output["avoid"]
        )


@dataclass
class SensiblePrices(Evaluator):
    """Share of ideas priced between 15% and 100% of the budget: not trivially cheap."""

    def evaluate(self, ctx: EvaluatorContext) -> float:
        budget = ctx.inputs.get("budget")
        if budget is None:
            return 1.0
        ideas = ctx.output.ideas
        return sum(0.15 * budget <= i.price <= budget for i in ideas) / len(ideas)


def load_dataset() -> Dataset[dict, dict, dict]:
    dataset = Dataset[dict, dict, dict].from_file(CASES)
    for evaluator in (
        IsInstance(type_name="GiftIdeas"),
        RightCount(),
        TouchesThemes(),
        UsesInterests(),
        AvoidsWhatTheyDislike(),
        SensiblePrices(),
    ):
        dataset.add_evaluator(evaluator)
    return dataset


# --- the task under test: the real agent, the same code path as POST /suggest ------
async def suggest(inputs: dict) -> GiftIdeas:
    profile = SuggestRequest.model_validate(inputs)
    result = await suggest_agent.run(prompt_for(profile), deps=profile, usage_limits=LIMITS)
    usage = result.usage
    increment_eval_metric("requests", usage.requests)  # cost drivers, per case
    increment_eval_metric("tokens", usage.total_tokens)
    return result.output


def run(model: str = MODEL):
    """Score `model` on every case. "offline" means the plain-code baseline."""
    offline = model == "offline"
    with suggest_agent.override(model=offline_model if offline else model):
        return load_dataset().evaluate_sync(
            suggest,
            name="offline-baseline" if offline else model,
            progress=False,
            max_concurrency=2,  # be gentle with free-tier rate limits
        )


def save(report, model: str) -> Path:
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / f"{date.today().isoformat()}_{model.replace(':', '-')}.md"
    table = report.render(width=120, include_durations=False)
    path.write_text(
        f"# Gift ideas evaluation\n\n- Date: {date.today().isoformat()}\n- Model: `{model}`\n"
        f"- Cases: {len(report.cases)} passed through, {len(report.failures)} failed\n\n"
        f"```\n{table}\n```\n",
        encoding="utf-8",
    )
    return path


if __name__ == "__main__":
    report = run()
    report.print(width=120, include_durations=MODEL != "offline")
    if "--save" in sys.argv:
        print(f"Saved {save(report, MODEL)}")
