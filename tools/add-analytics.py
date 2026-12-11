"""Add the Cloudflare Web Analytics snippet to every page of sjvassallo.com.

Every served .html file gets the snippet just before </body>, once. Running it
again changes nothing. It also runs on GitHub after every push
(.github/workflows/analytics.yml), so a page added later is tracked even if
nobody remembers the snippet.

Run from the repository root:  python tools/add-analytics.py
"""
from pathlib import Path
import sys

# The site's Cloudflare Web Analytics token. It is public: it appears in every page's source.
TOKEN = "303a0c7b43f749b695584abc5d080c18"

ROOT = Path(__file__).resolve().parent.parent
MARK = "static.cloudflareinsights.com/beacon.min.js"
SNIPPET = ("<!-- Cloudflare Web Analytics --><script type='module' src='https://" + MARK + "' "
           "data-cf-beacon='{\"token\": \"%s\"}'></script><!-- End Cloudflare Web Analytics -->\n")
SKIP_DIRS = {".git", ".github", "node_modules"}
# Pages in tools/ are build inputs, not served pages, except the Columbia template,
# which needs the snippet so a rebuild keeps it.
TOOLS_KEEP = {"page.template.html"}


def pages():
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT)
        if SKIP_DIRS & set(rel.parts):
            continue
        if rel.parts[0] == "tools" and rel.name not in TOOLS_KEEP:
            continue
        yield p


def main():
    if not TOKEN:
        print("No token set in tools/add-analytics.py; nothing to do.")
        return 0
    changed = []
    for p in pages():
        with open(p, encoding="utf-8", newline="") as f:  # keep the file's own line endings
            text = f.read()
        if MARK in text:
            continue
        i = text.lower().rfind("</body>")
        if i < 0:
            print("skipped (no </body>):", p.relative_to(ROOT))
            continue
        eol = "\r\n" if "\r\n" in text else "\n"
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(text[:i] + (SNIPPET % TOKEN).replace("\n", eol) + text[i:])
        changed.append(str(p.relative_to(ROOT)))
    for c in changed:
        print("added to", c)
    if not changed:
        print("Every page already has the snippet.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
