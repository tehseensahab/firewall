#!/usr/bin/env python3
"""Submit new and changed FirewallSync URLs to IndexNow (Bing and partners).

Usage: indexnow.py [--since GIT_SHA] [--days N] [--all] [--dry-run]

URLs come from the live sitemap, so drafts, future-dated posts and noindex tag
pages are never sent. A URL is submitted when its Markdown file changed since
GIT_SHA, or its sitemap lastmod is within the last N days.
"""
import argparse
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

SITE = "https://firewallsync.com"
HOST = "firewallsync.com"
ENDPOINT = "https://api.indexnow.org/indexnow"
ROOT = pathlib.Path(__file__).resolve().parent.parent
NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
UA = {"User-Agent": "FirewallSync-IndexNow/1.0 (+https://firewallsync.com/)"}


def find_key():
    keys = [p for p in (ROOT / "static").glob("*.txt")
            if re.fullmatch(r"[0-9a-f]{32}", p.stem) and p.read_text().strip() == p.stem]
    if len(keys) != 1:
        sys.exit(f"Expected one IndexNow key file in static/, found {len(keys)}")
    return keys[0].stem


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8")


def wait_for_key(key, tries=10, delay=30):
    url = f"{SITE}/{key}.txt"
    for n in range(tries):
        try:
            if get(url).strip() == key:
                return
            error = "unexpected content"
        except (urllib.error.URLError, TimeoutError) as e:
            error = e
        print(f"Key file not ready ({error}), try {n + 1}/{tries}", flush=True)
        time.sleep(delay)
    sys.exit(f"Key file is not live at {url}")


def live_sitemap():
    """Return {url: lastmod datetime or None}."""
    pages = {}
    for node in ET.fromstring(get(f"{SITE}/sitemap.xml")).findall("s:url", NS):
        mod = node.findtext("s:lastmod", None, NS)
        pages[node.findtext("s:loc", None, NS).strip()] = (
            dt.datetime.fromisoformat(mod.strip()) if mod else None)
    return pages


def path_to_url(path):
    """content/posts/foo/index.md -> https://firewallsync.com/posts/foo/"""
    rel = re.sub(r"(^|/)_?index$", "", path.removeprefix("content/").removesuffix(".md"))
    return f"{SITE}/{rel}/" if rel else f"{SITE}/"


def changed_urls(since):
    if not since or set(since) == {"0"}:
        return set()
    out = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=d", since, "HEAD", "--", "content"],
        cwd=ROOT, capture_output=True, text=True)
    if out.returncode:
        print(f"git diff failed, using lastmod only: {out.stderr.strip()}")
        return set()
    return {path_to_url(p) for p in out.stdout.splitlines() if p.endswith(".md")}


def submit(key, urls):
    body = json.dumps({"host": HOST, "key": key, "keyLocation": f"{SITE}/{key}.txt",
                       "urlList": urls}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={
        **UA, "Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow accepted {len(urls)} URL(s): HTTP {r.status}")
    except urllib.error.HTTPError as e:
        sys.exit(f"IndexNow rejected the request: HTTP {e.code} {e.read().decode(errors='replace')}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="")
    ap.add_argument("--days", type=float, default=2)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    key = find_key()
    if not a.dry_run:
        wait_for_key(key)
    pages = live_sitemap()
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=a.days)
    changed = changed_urls(a.since)
    # Section pages inherit the newest post's date, so only posts use lastmod.
    recent = {u for u, m in pages.items() if m and m >= cutoff and u.startswith(f"{SITE}/posts/")}
    urls = sorted(pages if a.all else (changed | recent) & pages.keys())

    for u in sorted(changed - pages.keys()):
        print(f"Skipped, not in the live sitemap: {u}")
    for u in urls:
        print(f"Submit: {u}")
    if not urls:
        print("Nothing to submit")
    elif not a.dry_run:
        submit(key, urls)


if __name__ == "__main__":
    main()
