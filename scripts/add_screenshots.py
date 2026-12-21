"""Adds your REAL screenshots to README.md.

Run from the project root:   python scripts/add_screenshots.py
Only files that actually exist in docs/screenshots/ are linked, so the README never shows broken images.
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = [("01-landing.png", "Landing page"), ("02-chat-english.png", "Chat (English)"), ("03-chat-hindi.png", "Chat (Hindi)"),
         ("04-chat-kannada.png", "Chat (Kannada)"), ("05-faq-explorer.png", "FAQ Explorer"), ("06-about.png", "About page"),
         ("07-dark-mode.png", "Dark mode"), ("08-mobile-chat.png", "Mobile view (chat)")]
folder, readme = os.path.join(ROOT, "docs", "screenshots"), os.path.join(ROOT, "README.md")
found = [(f, c) for f, c in SHOTS if os.path.isfile(os.path.join(folder, f))]
missing = [f for f, _ in SHOTS if f not in [x for x, _ in found]]
if not found:
    sys.exit("No screenshots found in docs/screenshots/. Save your PNG files there first (see the names in this script).")
block = "## 13. Screenshots\nScreenshots of the running application (Flask + Vite), captured in a headless Chromium browser. Inter and Noto Sans fonts were loaded only to render these captures, so your own browser's fonts will look slightly different.\n\n" + "".join(f"### {c}\n![{c}](docs/screenshots/{f})\n\n" for f, c in found)
if missing: block += "*Not captured yet: " + ", ".join(missing) + "*\n"
text = open(readme, encoding="utf-8").read()
i = text.index("## 13. Screenshots")
open(readme, "w", encoding="utf-8").write(text[:i] + block)
print(f"README updated with {len(found)} screenshot(s)." + (f" Missing: {', '.join(missing)}" if missing else ""))
