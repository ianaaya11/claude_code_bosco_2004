"""Lightweight content moderation for member posts.

Rejects offensive language so it never gets stored. This is a pragmatic
word-list filter (case-insensitive, with basic leetspeak normalisation and
word-boundary matching) — not a perfect classifier, but it stops the obvious
stuff. Extend BANNED_WORDS as needed.
"""

import re

# Base list of disallowed terms (kept deliberately small/obvious). Add more as
# the community needs. Matching is case-insensitive and on word boundaries.
BANNED_WORDS = {
    "fuck", "shit", "bitch", "bastard", "asshole", "dick", "piss",
    "cunt", "slut", "whore", "faggot", "nigger", "nigga", "retard",
    "motherfucker", "cock", "pussy", "douche", "wanker", "prick",
}

# Map common leetspeak substitutions back to letters before matching.
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s",
                       "7": "t", "@": "a", "$": "s", "!": "i"})


def _normalise(text: str) -> str:
    lowered = text.lower().translate(_LEET)
    # collapse repeated characters (e.g. "shiiit" -> "shit"-ish) lightly
    return re.sub(r"(.)\1{2,}", r"\1\1", lowered)


def find_offensive(text: str) -> list[str]:
    """Return the list of banned words found in the text (empty if clean)."""
    normalised = _normalise(text)
    tokens = re.findall(r"[a-z]+", normalised)
    hits = {t for t in tokens if t in BANNED_WORDS}
    # Also catch banned words embedded without spaces (e.g. "you_areanidiot").
    for word in BANNED_WORDS:
        if word in normalised.replace(" ", ""):
            hits.add(word)
    return sorted(hits)


def is_offensive(text: str) -> bool:
    return bool(find_offensive(text))
