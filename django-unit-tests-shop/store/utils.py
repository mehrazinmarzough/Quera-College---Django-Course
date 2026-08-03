def normalize_username(value: str) -> str:
    if value is None:
        raise ValueError("username is required")

    normalized = " ".join(value.strip().split()).lower()
    if not normalized:
        raise ValueError("username is required")
    return normalized
