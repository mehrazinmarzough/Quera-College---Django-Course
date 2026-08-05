from __future__ import annotations

from math import ceil

def calculate_reading_time(text: str, words_per_minute: int = 200) -> int:
    if words_per_minute <= 0:
        raise ValueError("words_per_minute must be positive")
    word_total = len([word for word in str(text).split() if word])
    if word_total == 0:
        return 1
    return max(1, ceil(word_total / words_per_minute))

def engagement_tier(views: int, likes: int, comments: int) -> str:
    for name, value in {"views": views, "likes": likes, "comments": comments}.items():
        if value < 0:
            raise ValueError(f"{name} cannot be negative")
    score = views + likes * 4 + comments * 2
    if views < 100 and likes < 10:
        return "new"
    if score < 500:
        return "growing"
    return "featured"

def can_archive(status: str, views: int) -> bool:
    if views < 0:
        raise ValueError("views cannot be negative")
    if status not in {"draft", "published", "archived"}:
        raise ValueError("invalid status")
    if status == "draft":
        return False
    if status == "archived":
        return True
    return views < 10
