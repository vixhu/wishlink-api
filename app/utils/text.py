import re
import unicodedata

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def slugify(value: str) -> str:
    text = strip_text(value) or ""
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    text = _SLUG_RE.sub("-", text).strip("-")
    return text[:255] or "campaign"


def strip_text(value: str | None) -> str | None:
    if value is None:
        return None
    return str(value).strip()


def strip_and_lower(value: str | None) -> str | None:
    text = strip_text(value)
    if text is None:
        return None
    return text.lower()
