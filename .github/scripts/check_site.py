#!/usr/bin/env python3
"""Checks the static site for broken internal links, sitemap drift and stale
content hashes. Standard library only. Run from the repository root:

    python3 .github/scripts/check_site.py
"""
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
ORIGIN = "https://projectfermat.vercel.app"
HASHED_NAME = re.compile(r"^[a-z0-9-]+\.([0-9a-f]{12})\.[a-z0-9]+$")
# Files that Vercel caches for a year and so must carry a content hash.
MUST_BE_HASHED = ["styles*.css", "fonts/*", "logos/*", "photos/*"]
NOT_IN_SITEMAP = {"/404"}

errors = []


def error(where, message):
    errors.append(f"{where}: {message}")


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []  # (line, url)
        self.ids = set()
        self.canonical = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        line = self.getpos()[0]
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        for name in ("href", "src", "poster"):
            if attrs.get(name):
                self.refs.append((line, attrs[name]))
        for candidate in (attrs.get("srcset") or "").split(","):
            if candidate.strip():
                self.refs.append((line, candidate.split()[0]))
        if tag == "meta" and (attrs.get("content") or "").startswith(ORIGIN):
            self.refs.append((line, attrs["content"]))
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href")


def route_of(page):
    """mission.html -> /mission, index.html -> / (Vercel cleanUrls)."""
    return "/" if page.name == "index.html" else "/" + page.stem


def internal_path(url):
    """Path and fragment of a URL on this site, or None if it points elsewhere."""
    parts = urlsplit(url)
    if parts.scheme or parts.netloc:
        if f"{parts.scheme}://{parts.netloc}" != ORIGIN:
            return None
    elif not parts.path and not parts.fragment:
        return None
    return unquote(parts.path), unquote(parts.fragment)


def check_ref(where, url, own_route, pages):
    target = internal_path(url)
    if target is None:
        return
    path, fragment = target
    if path and not path.startswith("/"):
        error(where, f"'{url}' is a relative path; use a root-absolute one")
        return
    path = path or own_route
    if path in pages:
        if fragment and fragment not in pages[path].ids:
            error(where, f"'{url}' points at a missing id '#{fragment}'")
        return
    if path.endswith(".html") and (ROOT / path[1:]).is_file():
        error(where, f"'{url}' should use the clean path without .html")
        return
    if path != "/" and not path.endswith("/") and (ROOT / path[1:]).is_file():
        return
    error(where, f"'{url}' does not resolve to a page or file")


def check_links(pages):
    for route, page in pages.items():
        for line, url in page.refs:
            check_ref(f"{page.file}:{line}", url, route, pages)
    for css in sorted(ROOT.glob("*.css")):
        for n, text in enumerate(css.read_text(encoding="utf-8").splitlines(), 1):
            for url in re.findall(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", text):
                if not url.startswith("data:"):
                    check_ref(f"{css.name}:{n}", url, "/", pages)
    for name in ("llms.txt", "llms-full.txt", "robots.txt"):
        file = ROOT / name
        if not file.is_file():
            continue
        for n, text in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            for url in re.findall(re.escape(ORIGIN) + r"[^\s)>\]\"']*", text):
                check_ref(f"{name}:{n}", url.rstrip(".,;:"), "/", pages)


def check_sitemap(pages):
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    try:
        root = ET.parse(ROOT / "sitemap.xml").getroot()
    except (OSError, ET.ParseError) as exc:
        error("sitemap.xml", f"cannot be read: {exc}")
        return
    listed = []
    for url in root.findall("s:url", ns):
        loc = (url.findtext("s:loc", "", ns) or "").strip()
        lastmod = (url.findtext("s:lastmod", "", ns) or "").strip()
        if not loc.startswith(ORIGIN + "/"):
            error("sitemap.xml", f"'{loc}' is not under {ORIGIN}/")
            continue
        route = loc[len(ORIGIN):]
        listed.append(route)
        if route not in pages:
            error("sitemap.xml", f"'{loc}' has no matching page")
        elif route in NOT_IN_SITEMAP:
            error("sitemap.xml", f"'{loc}' should not be listed")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", lastmod):
            error("sitemap.xml", f"'{loc}' needs a <lastmod> in YYYY-MM-DD form")
    for route in sorted(set(listed)):
        if listed.count(route) > 1:
            error("sitemap.xml", f"'{route}' is listed more than once")
    for route, page in pages.items():
        if route in NOT_IN_SITEMAP:
            continue
        if route not in listed:
            error("sitemap.xml", f"{page.file} ({route}) is missing")
        if page.canonical != ORIGIN + route:
            error(page.file, f"canonical is '{page.canonical}', expected '{ORIGIN + route}'")


def check_hashes():
    files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]
    for file in sorted(files):
        match = HASHED_NAME.match(file.name)
        if match:
            actual = hashlib.sha256(file.read_bytes()).hexdigest()[:12]
            if actual != match.group(1):
                rel = file.relative_to(ROOT)
                error(str(rel), f"name says {match.group(1)} but the content hash is "
                                f"{actual}; rename it and update every reference")
    for pattern in MUST_BE_HASHED:
        for file in sorted(ROOT.glob(pattern)):
            if file.is_file() and not HASHED_NAME.match(file.name):
                error(str(file.relative_to(ROOT)),
                      "needs a 12-character content hash in its name (name.<hash>.ext)")


def main():
    pages = {}
    for file in sorted(ROOT.glob("*.html")):
        parser = PageParser()
        parser.file = file.name
        parser.feed(file.read_text(encoding="utf-8"))
        pages[route_of(file)] = parser
    check_links(pages)
    check_sitemap(pages)
    check_hashes()
    if errors:
        print(f"{len(errors)} problem(s) found:\n")
        for line in errors:
            print(f"  {line}")
        return 1
    refs = sum(len(p.refs) for p in pages.values())
    print(f"OK: {len(pages)} pages, {refs} references, sitemap and content hashes all consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
