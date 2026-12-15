import socket
from urllib.error import URLError

import pytest

pytest.importorskip("ulauncher.api")
from ulauncher.api import effects

import main
from wikipedia import Article

FILTER = Article("Kalman filter", "Algorithm", "https://en.wikipedia.org/wiki/Kalman_filter")


@pytest.fixture
def ext(monkeypatch):
    # Extension() needs the env ulauncher passes to the extension process
    ours, theirs = socket.socketpair()
    monkeypatch.setenv("ULAUNCHER_EXTENSION_ID", "wikipedia")
    monkeypatch.setenv("SOCKETPAIR_FD", str(theirs.fileno()))
    monkeypatch.setenv("EXTENSION_PREFERENCES", '{"wiki": "w", "language": "fi"}')
    yield main.Wikipedia()
    ours.close()
    theirs.close()


def test_results_list_articles(ext, monkeypatch):
    calls = []
    monkeypatch.setattr(main, "search", lambda *args: calls.append(args) or [FILTER])
    (result,) = ext.on_input(" kalman ", "wiki")
    assert calls == [("kalman", "fi", main.MAX_RESULTS)]
    assert result.name == "Kalman filter"
    assert result.description == "Algorithm"
    # enter runs the first action
    assert list(result.actions) == ["wike", "browser"]


def test_hint_no_match_and_error_have_no_actions(ext, monkeypatch):
    (hint,) = ext.on_input("", "wiki")
    monkeypatch.setattr(main, "search", lambda *_: [])
    (no_match,) = ext.on_input("qwertyzzz", "wiki")
    monkeypatch.setattr(main, "search", lambda *_: (_ for _ in ()).throw(URLError("offline")))
    (error,) = ext.on_input("kalman", "wiki")
    assert [r.actions for r in (hint, no_match, error)] == [{}, {}, {}]
    assert "qwertyzzz" in no_match.name
    assert "offline" in error.description


def test_enter_opens_article_in_wike(ext, monkeypatch):
    monkeypatch.setattr(main, "search", lambda *_: [FILTER])
    launched = []
    monkeypatch.setattr(main.subprocess, "Popen", lambda cmd, **_: launched.append(cmd))
    effect = ext.on_result_activation("wike", ext.on_input("kalman", "wiki")[0])
    assert launched == [["flatpak", "run", "com.github.hugolabe.Wike", "--url", FILTER.url]]
    assert effect == effects.close_window()


def test_browser_action_and_missing_flatpak_open_the_url(ext, monkeypatch):
    monkeypatch.setattr(main, "search", lambda *_: [FILTER])
    result = ext.on_input("kalman", "wiki")[0]
    assert ext.on_result_activation("browser", result) == effects.open(FILTER.url)

    def no_flatpak(*_, **__):
        raise FileNotFoundError("flatpak")

    monkeypatch.setattr(main.subprocess, "Popen", no_flatpak)
    assert ext.on_result_activation("wike", result) == effects.open(FILTER.url)
