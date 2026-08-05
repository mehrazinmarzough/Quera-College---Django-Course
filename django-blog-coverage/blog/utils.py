from __future__ import annotations

import re

def normalize_title(title: str) -> str:
    if title is None:
        raise ValueError("title cannot be None")
    cleaned = " ".join(str(title).strip().split())
    if not cleaned:
        raise ValueError("title cannot be empty")
    return cleaned.title()

def build_slug(title: str) -> str:
    normalized = normalize_title(title).lower()
    slug = re.sub(r"[^a-z0-9]+", "-", normalized).strip("-")
    if not slug:
        raise ValueError("slug cannot be empty")
    return slug

def excerpt(text: str, limit: int = 12) -> str:
    if text is None:
        raise ValueError("text cannot be None")
    if limit <= 0:
        raise ValueError("limit must be positive")
    words = [word for word in str(text).split() if word]
    if not words:
        return ""
    if len(words) <= limit:
        return " ".join(words)
    return " ".join(words[:limit]) + "..."

def word_count(text: str) -> int:
    if text is None:
        raise ValueError("text cannot be None")
    return len([word for word in str(text).split() if word])
