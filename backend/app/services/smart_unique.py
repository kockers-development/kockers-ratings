from collections.abc import Sequence
import re
from difflib import SequenceMatcher
from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

_NUMBER_WORDS: dict[str, str] = {
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "ten": "10",
}

_STOP_WORDS: set[str] = {
    "ep",
    "feat",
    "ft",
    "part",
    "часть",
    "глава",
    "series",
    "nosphere",
}

_WORD_RE = re.compile(r"\b(" + "|".join(_NUMBER_WORDS.keys()) + r")\b")


def levenshtein_distance(a: str, b: str) -> int:
    """Compute Unicode character-level Levenshtein edit distance."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    if len(a) < len(b):
        a, b = b, a

    previous = list(range(len(b) + 1))
    for i, ch_a in enumerate(a, start=1):
        current = [i]
        for j, ch_b in enumerate(b, start=1):
            cost = 0 if ch_a == ch_b else 1
            current.append(
                min(
                    previous[j] + 1,
                    current[j - 1] + 1,
                    previous[j - 1] + cost,
                )
            )
        previous = current
    return previous[-1]


def normalize_and_tokenize(title: str) -> tuple[str, list[str]]:
    """Normalize title into sorted tokens and canonical string."""
    lowered = title.lower().strip()
    cleaned_chars = [ch if (ch.isalnum() or ch.isspace()) else " " for ch in lowered]
    cleaned = " ".join("".join(cleaned_chars).split())
    cleaned = _WORD_RE.sub(lambda m: _NUMBER_WORDS[m.group(0)], cleaned)

    raw_tokens = [tok for tok in cleaned.split() if tok]
    filtered_tokens = [tok for tok in raw_tokens if tok not in _STOP_WORDS]
    tokens = sorted(filtered_tokens if filtered_tokens else raw_tokens)
    return " ".join(tokens), tokens


def is_similar_title(new_title: str, existing_title: str) -> bool:
    """Determine if `new_title` collides with `existing_title`."""
    norm_new, tokens_new = normalize_and_tokenize(new_title)
    norm_existing, tokens_existing = normalize_and_tokenize(existing_title)

    if not norm_new or not norm_existing:
        return False
    if norm_new == norm_existing:
        return True

    set_new = set(tokens_new)
    set_existing = set(tokens_existing)
    if set_new and set_existing:
        overlap = len(set_new & set_existing) / max(len(set_new), len(set_existing))
        if overlap >= 0.70:
            return True

    if SequenceMatcher(None, norm_new, norm_existing).ratio() >= 0.70:
        return True

    if (
        min(len(norm_new), len(norm_existing)) > 4
        and levenshtein_distance(norm_new, norm_existing) <= 3
    ):
        return True

    return False


def ensure_smart_unique_title(
    db: Session,
    model: type[Any],
    column: Any,
    candidate_title: str,
    *,
    filters: dict[str, Any] | Sequence[Any] | None = None,
    exclude_id: str | None = None,
) -> None:
    """Raise HTTP 409 if a semantically similar title already exists."""
    norm_new, _ = normalize_and_tokenize(candidate_title)
    if not norm_new:
        raise HTTPException(
            status_code=422, detail="Title must contain letters or digits"
        )

    stmt = select(column)
    if filters:
        if isinstance(filters, dict):
            for attr_name, attr_val in filters.items():
                stmt = stmt.where(getattr(model, attr_name) == attr_val)
        else:
            for condition in filters:
                stmt = stmt.where(condition)
    if exclude_id:
        stmt = stmt.where(model.id != exclude_id)

    existing_titles = db.scalars(stmt).all()
    for existing_name in existing_titles:
        if existing_name and is_similar_title(candidate_title, existing_name):
            raise HTTPException(
                status_code=409,
                detail=f"Similar title already exists: {existing_name}",
            )
