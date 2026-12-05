from app.agent import prompt_for
from app.rules import mentions, same_title
from app.schemas import SuggestRequest


def test_mentions_matches_plural_and_case():
    assert mentions("Poetry Books for her", "book")
    assert mentions("A book about yoga", "books")
    assert not mentions("Bookshelf speaker", "book")  # a different word
    assert mentions("Dark chocolate box", "dark chocolate")
    assert not mentions("Dark roast coffee", "dark chocolate")


def test_same_title():
    assert same_title("Yoga mats", "yoga mat")
    assert not same_title("Yoga mat", "Yoga workshop")


def test_prompt_is_the_profile_only():
    profile = SuggestRequest(relationship="friend", interests=["יוגה"])
    assert prompt_for(profile) == (
        '{"relationship": "friend", "occasion": "birthday", "interests": ["יוגה"], '
        '"dislikes": [], "past_gifts": [], "count": 4}'
    )
