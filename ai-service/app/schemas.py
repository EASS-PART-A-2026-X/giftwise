"""The ai-service contract: what POST /suggest accepts and what it returns.

The backend sends a profile, never a name, birthday, email or free-text notes:
only what the ideas need. Docstrings and descriptions of the output models are
model-facing (Pydantic AI sends them to the model); notes for developers are comments.
"""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Word = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
Relationship = Literal["family", "partner", "friend", "colleague", "other"]
GiftStatus = Literal["idea", "planned", "purchased", "given"]
Reaction = Literal["loved", "liked", "meh"]

MAX_SHEKELS = 100_000


class PastGift(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    status: GiftStatus
    reaction: Reaction | None = None


class SuggestRequest(BaseModel):
    """One person's gift profile, as the backend sends it."""

    model_config = ConfigDict(extra="forbid")

    relationship: Relationship
    age: int | None = Field(default=None, ge=0, le=130, description="Age on the next birthday")
    occasion: Literal["birthday", "anniversary", "holiday", "wedding", "other"] = "birthday"
    interests: list[Word] = Field(default_factory=list, max_length=20)
    dislikes: list[Word] = Field(default_factory=list, max_length=20)
    budget: int | None = Field(default=None, ge=1, le=MAX_SHEKELS, description="Shekels")
    past_gifts: list[PastGift] = Field(default_factory=list, max_length=30)
    count: int = Field(default=4, ge=3, le=5)


class GiftIdea(BaseModel):
    """One concrete gift idea for this person."""

    title: str = Field(min_length=2, max_length=80, description="Short gift name, e.g. 'Yoga mat'")
    why: str = Field(
        min_length=5,
        max_length=300,
        description="One or two sentences: why it fits this person (their interests, age)",
    )
    price: int = Field(ge=0, le=MAX_SHEKELS, description="Typical price in Israel, in shekels")
    search: str = Field(
        min_length=2, max_length=80, description="What to type into a shop's search box"
    )


class GiftIdeas(BaseModel):
    """Gift ideas for one person, all different from each other and from past gifts."""

    ideas: list[GiftIdea] = Field(min_length=3, max_length=5)
