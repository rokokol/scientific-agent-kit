import re
from urllib.parse import unquote


def doi_from(value):
    if not isinstance(value, str):
        return None
    value = value.strip()
    resolver = re.match(r"https?://(?:dx\.)?doi\.org/", value, re.IGNORECASE)
    if resolver:
        value = unquote(re.split(r"[?#]", value[resolver.end():], maxsplit=1)[0])
    value = re.sub(r"^doi:\s*", "", value, flags=re.IGNORECASE)
    if re.fullmatch(r"10\.[0-9]{4,}/[^\s\x00-\x1f\x7f]+", value):
        return value.lower()
    return None
