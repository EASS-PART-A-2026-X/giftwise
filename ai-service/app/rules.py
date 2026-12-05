"""Small text rules shared by the validator and the offline baseline."""

import re


def stems(text: str) -> set[str]:
    """Lower-case words, with a plural "s" dropped: "Books" and "book" match."""
    words = re.findall(r"\w+", text.lower())
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w for w in words}


def mentions(text: str, phrase: str) -> bool:
    """True if every word of `phrase` appears in `text` (e.g. a dislike in an idea)."""
    wanted = stems(phrase)
    return bool(wanted) and wanted <= stems(text)


def same_title(a: str, b: str) -> bool:
    return stems(a) == stems(b)
