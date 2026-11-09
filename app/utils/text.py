def strip_text(value: str | None) -> str | None:
    if value is None:
        return None
    return str(value).strip()


def strip_and_lower(value: str | None) -> str | None:
    text = strip_text(value)
    if text is None:
        return None
    return text.lower()
