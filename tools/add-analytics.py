"""Add the site's analytics snippets to every page of sjvassallo.com.

Three tools, each added just before </body>, once per page:
  - Cloudflare Web Analytics (no cookies)
  - Umami (no cookies): unique visitors, sources, and clicks on PDF links
  - Microsoft Clarity: scroll depth and heatmaps (cookies turned off in its settings)
A tool whose ID below is empty is skipped. Running this again changes nothing.
It also runs on GitHub after every push (.github/workflows/analytics.yml), so a
page added later is tracked even if nobody remembers the snippets.

Umami and Clarity only run on sjvassallo.com, so local previews are not counted.
To stop counting your own visits in a browser, open any page once with ?notrack
at the end of the address (sjvassallo.com/columbia/?notrack). Cloudflare, Umami and
Clarity then skip that browser until it is opened once with ?track.

A page that already has a tool's block (between its start and end comments) gets
the block updated to the current snippet; a page without it gets it added.

Run from the repository root:  python tools/add-analytics.py
"""
from pathlib import Path
import sys

# These IDs are public: they appear in every page's source.
CLOUDFLARE_TOKEN = "303a0c7b43f749b695584abc5d080c18"
UMAMI_WEBSITE_ID = "abb9fc33-2d0d-4e67-9dfa-d57c6bc0f0c1"  # from Umami: Settings > Websites > Edit > Website ID
CLARITY_PROJECT_ID = "ztkoq0f26i"  # from Clarity: Settings > Overview > Project ID

ROOT = Path(__file__).resolve().parent.parent

# Reads ?notrack / ?track and remembers the choice in this browser; true when opted out.
# Reads the address as first requested (some pages tidy the address bar before this runs).
OPTOUT = ("(function(){try{var n=performance.getEntriesByType&&performance.getEntriesByType(\"navigation\")[0],"
          "q=location.search+\"&\"+((n&&n.name)||\"\").split(\"#\")[0].replace(/^[^?]*\\??/,\"\"),k=\"umami.disabled\";"
          "if(/[?&]notrack(&|=|$)/.test(q))localStorage.setItem(k,\"1\");"
          "if(/[?&]track(&|=|$)/.test(q))localStorage.removeItem(k);"
          "return !!localStorage.getItem(k);}catch(e){return false;}})()")

# name, marker that shows the tool is already on a page, snippet, ID
TRACKERS = [
    ("Cloudflare", "static.cloudflareinsights.com/beacon.min.js",
     "<!-- Cloudflare Web Analytics --><script>if(!" + OPTOUT + "){(function(){var s=document.createElement(\"script\");"
     "s.defer=true;s.src=\"https://static.cloudflareinsights.com/beacon.min.js\";"
     "s.setAttribute(\"data-cf-beacon\",'{\"token\": \"%s\"}');document.head.appendChild(s);})();}</script>"
     "<!-- End Cloudflare Web Analytics -->\n",
     CLOUDFLARE_TOKEN),
    ("Umami", "cloud.umami.is/script.js",
     "<!-- Umami --><script>" + OPTOUT + ";</script>"
     "<script defer src=\"https://cloud.umami.is/script.js\" data-website-id=\"%s\" "
     "data-domains=\"sjvassallo.com\"></script>"
     "<script>document.addEventListener(\"click\",function(e){var a=e.target.closest&&e.target.closest('a[href$=\".pdf\"]');"
     "if(a&&window.umami)umami.track(\"PDF\",{file:a.getAttribute(\"href\"),page:location.pathname});});</script>"
     "<!-- End Umami -->\n",
     UMAMI_WEBSITE_ID),
    # Shows "Tracking is off/on in this browser" for a few seconds after ?notrack or ?track,
    # so the owner can see the opt-out took. Visitors without those words never see it.
    ("Opt-out notice", "sjv-optout-note",
     "<!-- Opt-out notice --><script data-notice=\"%s\">(function(){try{var n=performance.getEntriesByType&&performance.getEntriesByType(\"navigation\")[0],"
     "q=location.search+\"&\"+((n&&n.name)||\"\").split(\"#\")[0].replace(/^[^?]*\\??/,\"\"),"
     "off=/[?&]notrack(&|=|$)/.test(q),on=/[?&]track(&|=|$)/.test(q);if(!off&&!on)return;"
     "var d=document.createElement(\"div\");d.id=\"sjv-optout-note\";d.setAttribute(\"role\",\"status\");"
     "d.textContent=off?\"Tracking is off in this browser. Your visits will not be counted.\":\"Tracking is back on in this browser.\";"
     "d.style.cssText=\"position:fixed;left:50%%;bottom:24px;transform:translateX(-50%%);z-index:2147483647;"
     "background:#fff;color:#0F1D28;border:1px solid #C8D0D6;font:500 15px/1.4 system-ui,-apple-system,Segoe UI,sans-serif;padding:12px 18px;"
     "border-radius:10px;box-shadow:0 6px 24px rgba(0,0,0,.25);max-width:90vw;text-align:center;transition:opacity .6s\";"
     "document.body.appendChild(d);setTimeout(function(){d.style.opacity=\"0\";setTimeout(function(){d.remove()},700)},5000);"
     "}catch(e){}})();</script><!-- End Opt-out notice -->\n",
     "on"),
    ("Clarity", "www.clarity.ms/tag/",
     "<!-- Microsoft Clarity --><script>if(location.hostname===\"sjvassallo.com\"&&!" + OPTOUT.replace("%", "%%") + "){(function(c,l,a,r,i,t,y){"
     "c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;"
     "t.src=\"https://www.clarity.ms/tag/\"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);"
     "})(window,document,\"clarity\",\"script\",\"%s\");}</script><!-- End Microsoft Clarity -->\n",
     CLARITY_PROJECT_ID),
]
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
    active = [t for t in TRACKERS if t[3]]
    changed = []
    for p in pages():
        with open(p, encoding="utf-8", newline="") as f:  # keep the file's own line endings
            text = f.read()
        eol = "\r\n" if "\r\n" in text else "\n"
        added = []
        for name, mark, snippet, ident in active:
            block = (snippet % ident).replace("\n", eol)
            start = block[:block.index("-->") + 3]
            end_tag = block[block.rindex("<!--"):].rstrip()
            a = text.find(start)
            if a >= 0 and text.find(end_tag, a) >= 0:
                b = text.find(end_tag, a) + len(end_tag)
                if text[b:b + len(eol)] == eol:
                    b += len(eol)
                if text[a:b] != block:
                    text = text[:a] + block + text[b:]
                    added.append(name + " (updated)")
                continue
            if mark in text:
                continue
            i = text.lower().rfind("</body>")
            if i < 0:
                print("skipped (no </body>):", p.relative_to(ROOT))
                break
            text = text[:i] + block + text[i:]
            added.append(name)
        if added:
            with open(p, "w", encoding="utf-8", newline="") as f:
                f.write(text)
            changed.append(f"{p.relative_to(ROOT)}: {', '.join(added)}")
    for c in changed:
        print("added to", c)
    if not changed:
        print("Every page already has the snippets.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
