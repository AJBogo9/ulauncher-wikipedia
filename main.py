from __future__ import annotations

import subprocess

from ulauncher.api import Extension, Result, effects

from wikipedia import Article, search

MAX_RESULTS = 8
WIKE = "com.github.hugolabe.Wike"


class ArticleResult(Result):
    url: str = ""


def _result(article: Article) -> ArticleResult:
    return ArticleResult(
        name=article.title,
        description=article.description,
        # enter runs the first action
        actions={"wike": {"name": "Open in Wike"}, "browser": {"name": "Open in browser"}},
        url=article.url,
    )


class Wikipedia(Extension):
    def on_input(self, query: str, _trigger_id: str) -> list[Result]:
        query = (query or "").strip()
        if not query:
            return [Result(name="Search Wikipedia", description="Type the start of an article title")]
        try:
            articles = search(query, self.preferences.get("language"), MAX_RESULTS)
        except (OSError, ValueError) as err:
            # URLError and timeouts are OSErrors, bad JSON is a ValueError
            return [Result(name="Could not reach Wikipedia", description=str(err))]
        if not articles:
            return [Result(name=f"No article title starts with “{query}”", description="Try fewer letters")]
        return [_result(a) for a in articles]

    def on_result_activation(self, action_id: str, result) -> effects.EffectMessage:
        if action_id == "wike":
            try:
                # wike opens a new tab when it is already running
                subprocess.Popen(
                    ["flatpak", "run", WIKE, "--url", result["url"]],
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    start_new_session=True,
                )
                return effects.close_window()
            except OSError:
                pass
        return effects.open(result["url"])


if __name__ == "__main__":
    Wikipedia().run()
