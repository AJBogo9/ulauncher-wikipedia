# Wikipedia for Ulauncher

Search Wikipedia article titles from Ulauncher 6 and open them in [Wike](https://flathub.org/apps/com.github.hugolabe.Wike), a GNOME app for reading Wikipedia.

Type `w` and the start of a title. Each result shows the article's short description. Enter opens the article in Wike, in a new tab if Wike is already running. Alt+Enter also offers "Open in browser". Without Flatpak the article opens in the browser.

The results come from Wikipedia's own search box API (`/w/rest.php/v1/search/title`), so they match titles and redirects as you type, with some typo tolerance, but not article text.

The preferences set the keyword and the Wikipedia language (`en`, `fi`, ...).

## Install

```sh
flatpak install --user flathub com.github.hugolabe.Wike
scripts/dev-install.sh
systemctl --user restart ulauncher
```

`dev-install.sh` links this folder into `~/.local/share/ulauncher/extensions/wikipedia`, so edits load on the next restart.

## Development

`wikipedia.py` builds the request and parses the answer (stdlib only). `main.py` turns articles into Ulauncher results and starts Wike. Tests run on the system Python, the one Ulauncher starts extensions with:

```sh
uv venv --system-site-packages --python /usr/bin/python3
uv pip install pytest
.venv/bin/pytest
python3 scripts/try.py kalman      # live results in the terminal
python3 scripts/try.py otanie fi
```

`tests/kalman.json` is a real API answer, saved on 2026-12-15.

## License

MIT
