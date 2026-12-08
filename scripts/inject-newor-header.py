#!/usr/bin/env python3
"""Place or fill the Newor Media header-script markers on Tubzi site pages.

  python3 scripts/inject-newor-header.py
      Add the empty marker pair after the GA4 tag on every page in PAGES that
      lacks it.

  python3 scripts/inject-newor-header.py newor-header.html
      Replace whatever is between the markers on every page in PAGES with the
      contents of newor-header.html (re-run with a new file to update it).

games/*.html are game documents loaded inside play.html's iframe and must not
get the ad script; privacy.html is maintained by hand.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PAGES = [
    "index.html",
    "play.html",
    "all-games.html",
    "about.html",
    "advertise.html",
    "blog.html",
    "contact.html",
    "dmca.html",
    "link-hub.html",
    "terms.html",
    "tubchat/index.html",
    "tubchat/room.html",
]

START = "<!-- NEWOR_HEADER_START: Newor Media site-wide header script goes between these markers (scripts/inject-newor-header.py) -->"
END = "<!-- NEWOR_HEADER_END -->"
MARKER_RE = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
GA_END_RE = re.compile(r"gtag\('config', 'G-MSRCFHRBDK'\);\s*</script>\n")


def main() -> int:
    snippet = None
    if len(sys.argv) > 1:
        snippet = Path(sys.argv[1]).read_text(encoding="utf-8").strip()

    for rel in PAGES:
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        if START not in text:
            m = GA_END_RE.search(text)
            if not m:
                print(f"skip (no GA tag to anchor on): {rel}")
                continue
            text = text[: m.end()] + START + "\n" + END + "\n" + text[m.end() :]
            action = "marker added"
        else:
            action = "marker present"
        if snippet is not None:
            block = START + "\n" + snippet + "\n" + END
            text = MARKER_RE.sub(lambda _: block, text, count=1)
            action += ", snippet written"
        path.write_text(text, encoding="utf-8")
        print(f"{action}: {rel}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
