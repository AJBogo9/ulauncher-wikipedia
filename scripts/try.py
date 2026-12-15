"""Print live results in the terminal: python3 scripts/try.py kalman [lang]"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from wikipedia import search

lang = sys.argv[2] if len(sys.argv) > 2 else "en"
for article in search(sys.argv[1], lang, 8):
    print(f"{article.title:40} {article.description[:60]:60} {article.url}")
