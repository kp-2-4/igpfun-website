#!/usr/bin/env python3
"""Rewrite the shared shell (head, masthead, footer) around every page in website/.

The point of this script is IDEMPOTENCE. Each page carries markers:

    <!-- content:start -->
      ...the only part a human ever edits...
    <!-- content:end -->

reshell.py reads that body back out of the file itself, then regenerates
everything outside the markers from tools/shell/*.html. Running it twice changes
nothing. That means someone can edit page text in the GitHub web UI forever, and
a later nav change still propagates without clobbering their edits.

Per-page metadata lives in an HTML comment on the line after content:start:

    <!-- meta: title=Calendar | desc=The 2026 Season 2 schedule | robots=noindex -->

Usage:
    python3 tools/reshell.py            # rewrite every page
    python3 tools/reshell.py --check    # exit 1 if any page is out of date
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "website")
SHELL = os.path.join(ROOT, "tools", "shell")

START = "<!-- content:start -->"
END = "<!-- content:end -->"
META_RE = re.compile(r"<!--\s*meta:(.*?)-->", re.S)

SITE_NAME = "iGPFun"
DEFAULT_DESC = "iGPFun, an iRacing Super Formula Lights league racing every Sunday since 2003."


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def parse_meta(body):
    """Pull the optional meta comment out of a page body."""
    m = META_RE.search(body)
    if not m:
        return {}
    out = {}
    for part in m.group(1).split("|"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def escape_attr(s):
    return (s.replace("&", "&amp;").replace('"', "&quot;")
             .replace("<", "&lt;").replace(">", "&gt;"))


def build(page_rel, body, shell):
    """Assemble a full document for one page."""
    depth = page_rel.count("/")
    root = "../" * depth
    slug = os.path.splitext(os.path.basename(page_rel))[0]

    meta = parse_meta(body)
    title = meta.get("title", slug.replace("-", " ").title())
    full_title = title if title == SITE_NAME else "%s | %s" % (title, SITE_NAME)
    desc = meta.get("desc", DEFAULT_DESC)

    robots = ""
    if meta.get("robots"):
        robots = '<meta name="robots" content="%s">\n' % escape_attr(meta["robots"])

    head = (shell["head"]
            .replace("{{TITLE}}", escape_attr(full_title))
            .replace("{{DESCRIPTION}}", escape_attr(desc))
            .replace("{{ROBOTS}}", robots))

    nav = shell["nav"]
    # Mark the current page in the nav for a11y and styling. Briefing pages
    # highlight the Race Briefing tab, since that is how visitors reach them.
    active = "race-briefing" if page_rel.startswith("briefings/") else slug
    nav = nav.replace("{{CUR:%s}}" % active, ' aria-current="page"')
    nav = re.sub(r"\{\{CUR:[a-z0-9-]+\}\}", "", nav)

    parts = [head, nav, "\n", START, "\n", body.strip("\n"), "\n", END, "\n",
             shell["footer"]]
    doc = "".join(parts)
    return doc.replace("{{ROOT}}", root)


def main():
    check_only = "--check" in sys.argv

    shell = {name: read(os.path.join(SHELL, name + ".html"))
             for name in ("head", "nav", "footer")}

    pages = []
    for dirpath, dirnames, filenames in os.walk(SITE):
        dirnames[:] = [d for d in dirnames if d not in ("assets", "data")]
        for fn in sorted(filenames):
            if fn.endswith(".html"):
                full = os.path.join(dirpath, fn)
                pages.append((os.path.relpath(full, SITE).replace(os.sep, "/"), full))
    pages.sort()

    changed, skipped = [], []
    for rel, full in pages:
        text = read(full)
        if START not in text or END not in text:
            skipped.append(rel)
            continue
        body = text.split(START, 1)[1].rsplit(END, 1)[0]
        doc = build(rel, body, shell)
        if doc != text:
            changed.append(rel)
            if not check_only:
                with open(full, "w", encoding="utf-8") as fh:
                    fh.write(doc)

    for rel in skipped:
        print("SKIP (no content markers): %s" % rel)

    if check_only:
        for rel in changed:
            print("OUT OF DATE: %s" % rel)
        print("%d page(s) checked, %d out of date" % (len(pages), len(changed)))
        return 1 if (changed or skipped) else 0

    for rel in changed:
        print("rewrote %s" % rel)
    print("%d page(s) processed, %d rewritten, %d skipped"
          % (len(pages), len(changed), len(skipped)))
    return 1 if skipped else 0


if __name__ == "__main__":
    sys.exit(main())
