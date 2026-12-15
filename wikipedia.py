"""Wikipedia title search. Stdlib only, no Ulauncher import."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

# contact url lifts wikimedia's limit from 10 to 200 requests a minute
USER_AGENT = "ulauncher-wikipedia/0.1 (https://github.com/AJBogo9/ulauncher-wikipedia)"
TIMEOUT = 5


@dataclass(frozen=True)
class Article:
    title: str
    description: str
    url: str


def _lang(lang: str | None) -> str:
    # the language becomes part of a host name, so only allow wiki codes
    lang = (lang or "").strip().lower()
    return lang if re.fullmatch(r"[a-z][a-z0-9-]{0,20}", lang) else "en"


def search_url(query: str, lang: str | None, limit: int) -> str:
    params = urlencode({"q": query, "limit": limit})
    return f"https://{_lang(lang)}.wikipedia.org/w/rest.php/v1/search/title?{params}"


def article_url(lang: str | None, key: str) -> str:
    return f"https://{_lang(lang)}.wikipedia.org/wiki/{quote(key)}"


def parse(data: dict, lang: str | None) -> list[Article]:
    return [
        Article(page["title"], page.get("description") or "", article_url(lang, page["key"]))
        for page in data.get("pages", [])
    ]


def search(query: str, lang: str | None, limit: int) -> list[Article]:
    """Articles whose title starts like the query, as in Wikipedia's search box."""
    request = Request(search_url(query, lang, limit), headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=TIMEOUT) as response:
        return parse(json.load(response), lang)
