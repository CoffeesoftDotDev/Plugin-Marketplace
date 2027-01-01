#!/usr/bin/env python3
"""Check the links of a built documentation site as served at its publication URL.

Usage: check_links.py <html-dir> [--base-url URL] [--external] [--private URL-PREFIX]
The folder holds English at its root and French in fr/, with a switcher between each page pair.
Exit code 1 when a link is confirmed broken or a language pair is incomplete, 2 on a usage error.
Standard library only.
"""

import argparse
import http.client
import ipaddress
import socket
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin, urlsplit

LINK_ATTRIBUTES = {"a": "href", "area": "href", "link": "href", "img": "src",
                   "script": "src", "source": "src", "iframe": "src", "object": "data"}
# Connection hints name an origin, not a document.
HINT_RELS = {"preconnect", "dns-prefetch"}
LOCAL_BASE = "http://site.invalid/"


class Page(HTMLParser):
    def __init__(self, text: str):
        super().__init__()
        self.links: list[str] = []
        self.anchors: set[str] = set()
        self.lang = ""
        self.switches: dict[str, str] = {}
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "html":
            self.lang = values.get("lang") or ""
        if tag == "a" and values.get("hreflang") and values.get("href"):
            self.switches[values["hreflang"]] = values["href"].strip()
        if values.get("id"):
            self.anchors.add(values["id"])
        if tag == "a" and values.get("name"):
            self.anchors.add(values["name"])
        link = values.get(LINK_ATTRIBUTES.get(tag, ""))
        if link is not None and not (tag == "link" and values.get("rel") in HINT_RELS):
            self.links.append(link.strip())


def resolve_file(files: set[str], path: str) -> str | None:
    """Map a path under the site root to a built file, case-sensitively like the host."""
    if not path or path.endswith("/"):
        candidates = [f"{path}index.html"]
    else:
        candidates = [path, f"{path}.html", f"{path}/index.html"]
    return next((c for c in candidates if c in files), None)


def load_pages(root: Path) -> tuple[set[str], dict[str, Page]]:
    files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    pages = {
        name: Page((root / name).read_text(encoding="utf-8", errors="replace"))
        for name in sorted(files)
        if name.endswith(".html")
        and not {"_static", "_sources", "_downloads"} & set(name.split("/")[:-1])
    }
    return files, pages


def check_languages(root: Path, base_url: str) -> list[str]:
    """Every page exists in English (root) and French (fr/), and each switches to the other."""
    base = urlsplit(base_url)
    # Only Sphinx pages carry a switcher; raw HTML extras are not documentation pages.
    pages = {n: p for n, p in load_pages(root)[1].items()
             if any("_static/documentation_options.js" in link for link in p.links)}
    english = {name for name in pages if not name.startswith("fr/")}
    french = {name.removeprefix("fr/") for name in pages if name.startswith("fr/")}
    problems = [f"fr/{name} is missing: {name} has no French page" for name in sorted(english - french)]
    problems += [f"{name} is missing: fr/{name} has no English page" for name in sorted(french - english)]
    for name in sorted(english & french):
        for page, lang, other, target in ((name, "en", "fr", f"fr/{name}"), (f"fr/{name}", "fr", "en", name)):
            if pages[page].lang.split("-")[0] != lang:
                problems.append(f"{page}: <html lang> is '{pages[page].lang}', expected '{lang}'")
            link = pages[page].switches.get(other)
            url = urlsplit(urljoin(urljoin(base_url, page), link or ""))
            same = link and url.netloc == base.netloc and unquote(url.path) == f"{unquote(base.path)}{target}"
            if not same:
                problems.append(f"{page}: no switcher link (hreflang={other}) to {target}")
    return problems


def check_site(root: Path, base_url: str) -> tuple[list[str], dict[str, list[str]], int]:
    """Return (broken internal links, external URL -> pages, internal links checked)."""
    base = urlsplit(base_url)
    files, pages = load_pages(root)
    broken: list[str] = []
    external: dict[str, list[str]] = {}
    checked = 0
    for name, page in pages.items():
        page_url = urljoin(base_url, name)
        for link in page.links:
            try:
                url = urlsplit(urljoin(page_url, link))
                absolute = bool(urlsplit(link).netloc)
            except ValueError:
                broken.append(f"{name}: '{link}' is not a valid URL")
                continue
            if url.scheme not in ("http", "https"):
                continue
            same_host = url.netloc.lower() == base.netloc.lower()
            under_base = url.path.startswith(base.path) or f"{url.path}/" == base.path
            if not same_host or (absolute and not under_base):
                external.setdefault(urldefrag(url.geturl())[0], []).append(name)
                continue
            checked += 1
            if not under_base:
                broken.append(f"{name}: '{link}' leaves the publication path {base.path}")
                continue
            target = resolve_file(files, unquote(url.path[len(base.path):]))
            if target is None:
                broken.append(f"{name}: '{link}' points to a missing page or file")
                continue
            fragment = unquote(url.fragment)
            if fragment and fragment != "top" and target in pages and fragment not in pages[target].anchors:
                broken.append(f"{name}: '{link}' points to a missing anchor in {target}")
    return list(dict.fromkeys(broken)), external, checked


def public_address(url: str) -> bool:
    """Refuse loopback and private hosts, so that a page cannot make the check probe them."""
    host = urlsplit(url).hostname
    if not host:
        return False
    addresses = {info[4][0] for info in socket.getaddrinfo(host, None)}
    return all(ipaddress.ip_address(a.split("%")[0]).is_global for a in addresses)


class PublicRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).scheme not in ("http", "https") or not public_address(newurl):
            raise urllib.error.URLError("redirect to a non-public address")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def probe(url: str, timeout: float) -> int:
    """Return the HTTP status of a URL; raise OSError when there is no HTTP answer."""
    if not public_address(url):
        raise OSError("not a public address")
    opener = urllib.request.build_opener(PublicRedirects)
    status = 0
    # Some servers reject HEAD, so a failure is confirmed with GET.
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, method=method, headers={"User-Agent": "dev-docs-site-check"})
        try:
            with opener.open(request, timeout=timeout) as response:
                return response.status
        except urllib.error.HTTPError as exc:
            status = exc.code
    return status


def classify(url: str, private: list[str], timeout: float, fetch=probe) -> tuple[str, str]:
    """Return ('ok' | 'broken' | 'inconclusive', reason)."""
    try:
        status = fetch(url, timeout)
    except (OSError, ValueError, http.client.HTTPException) as exc:
        return "inconclusive", f"no HTTP answer ({getattr(exc, 'reason', exc)})"
    if status < 400:
        return "ok", ""
    if status in (404, 410):
        # GitHub also answers 404 to anonymous requests for private and login-only pages.
        lowered = url.lower()
        hidden = urlsplit(lowered).hostname == "github.com" or any(
            lowered == p.lower().rstrip("/") or lowered.startswith(p.lower().rstrip("/") + "/") for p in private)
        if hidden:
            return "inconclusive", f"HTTP {status} without authentication, verify while signed in"
        return "broken", f"HTTP {status}"
    return "inconclusive", f"HTTP {status}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("html", type=Path, help="folder produced by sphinx-build -b html")
    parser.add_argument("--base-url", default=LOCAL_BASE, help="publication URL, for example https://owner.github.io/repo/")
    parser.add_argument("--external", action="store_true", help="also request external links")
    parser.add_argument("--private", action="append", default=[], help="URL prefix that needs authentication")
    parser.add_argument("--timeout", type=float, default=10)
    args = parser.parse_args()
    root = args.html.resolve()
    if not (root / "index.html").is_file():
        parser.error(f"{root} has no index.html; build the site first")
    base_url = args.base_url.rstrip("/") + "/"

    broken, external, checked = check_site(root, base_url)
    languages = check_languages(root, base_url)
    inconclusive: list[str] = []
    for url, pages in sorted(external.items()):
        if not args.external:
            break
        verdict, reason = classify(url, args.private, args.timeout)
        line = f"{', '.join(sorted(set(pages)))}: {url} - {reason}"
        if verdict == "broken":
            broken.append(line)
        elif verdict == "inconclusive":
            inconclusive.append(line)

    for message in broken:
        print(f"BROKEN       {message}")
    for message in languages:
        print(f"LANGUAGE     {message}")
    for message in inconclusive:
        print(f"INCONCLUSIVE {message}")
    skipped = "" if args.external else " not"
    print(f"{checked} internal link(s) checked; {len(external)} external URL(s){skipped} checked: "
          f"{len(broken)} broken, {len(languages)} language problem(s), {len(inconclusive)} inconclusive")
    return 1 if broken or languages else 0


if __name__ == "__main__":
    sys.exit(main())
