import io
import json
import re
from pathlib import Path

import pytest

import wikipedia
from wikipedia import Article, article_url, parse, search_url

# a real response for "kalman", limit 3, saved 2026-12-15
KALMAN = json.loads((Path(__file__).parent / "kalman.json").read_text())


def test_parse_real_response():
    assert parse(KALMAN, "en") == [
        Article("Kálmán", "Name list", "https://en.wikipedia.org/wiki/K%C3%A1lm%C3%A1n"),
        Article(
            "Kalman filter",
            "Algorithm that estimates unknowns from a series of measurements over time",
            "https://en.wikipedia.org/wiki/Kalman_filter",
        ),
        Article("Maira Kalman", "American writer and illustrator", "https://en.wikipedia.org/wiki/Maira_Kalman"),
    ]


def test_parse_missing_description_and_empty_response():
    data = {"pages": [{"key": "X", "title": "X", "description": None}]}
    assert parse(data, "fi") == [Article("X", "", "https://fi.wikipedia.org/wiki/X")]
    assert parse({}, "en") == []


@pytest.mark.parametrize(
    ("key", "url"),
    [
        ("C++", "https://en.wikipedia.org/wiki/C%2B%2B"),
        ("AC/DC", "https://en.wikipedia.org/wiki/AC/DC"),
        ("Ohm's_law", "https://en.wikipedia.org/wiki/Ohm%27s_law"),
    ],
)
def test_article_url_escapes_key(key, url):
    assert article_url("en", key) == url


def test_search_url():
    assert search_url("linear alg", "fi", 8) == (
        "https://fi.wikipedia.org/w/rest.php/v1/search/title?q=linear+alg&limit=8"
    )


@pytest.mark.parametrize("lang", ["", "en.evil.com/x?", "  ", None])
def test_bad_language_falls_back_to_english(lang):
    assert search_url("x", lang, 1).startswith("https://en.wikipedia.org/")
    assert article_url(lang, "X") == "https://en.wikipedia.org/wiki/X"


def test_language_is_trimmed_and_lowercased():
    assert article_url(" FI ", "X") == "https://fi.wikipedia.org/wiki/X"


def test_search_sends_user_agent_with_contact_url(monkeypatch):
    # wikimedia allows 10 requests a minute without contact info, 200 with it
    sent = []

    def fake_urlopen(request, timeout):
        sent.append(request)
        return io.BytesIO(b'{"pages": []}')

    monkeypatch.setattr(wikipedia, "urlopen", fake_urlopen)
    wikipedia.search("x", "en", 1)
    assert re.search(r"\(https://\S+\)", sent[0].get_header("User-agent"))
