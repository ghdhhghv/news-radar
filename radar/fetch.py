"""Pull recent articles from every outlet in sources.py."""
import calendar
import hashlib
import html
import re
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

import feedparser
import requests

from .config import LOOKBACK_HOURS
from .sources import SOURCES

UA = {"User-Agent": "Mozilla/5.0 (news-radar; personal RSS reader)"}
TAG_RE = re.compile(r"<[^>]+>")


def clean(text: str, limit: int = 320) -> str:
    text = html.unescape(TAG_RE.sub(" ", text or ""))
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def google_news_url(site: str) -> str:
    q = urllib.parse.quote(f"site:{site} when:1d")
    return f"https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en"


def _get(url: str):
    try:
        r = requests.get(url, headers=UA, timeout=15)
        if r.status_code != 200:
            return []
        return feedparser.parse(r.content).entries or []
    except Exception:
        return []


def _entries_for(source: dict):
    entries = []
    for url in source["feeds"]:
        entries += _get(url)
    via_google = False
    if not entries:
        entries = _get(google_news_url(source["site"]))
        via_google = True
    return entries, via_google


def fetch_source(source: dict):
    now = time.time()
    cutoff = now - LOOKBACK_HOURS * 3600
    entries, via_google = _entries_for(source)
    items, seen = [], set()
    for e in entries:
        title = clean(e.get("title", ""), 220)
        if via_google:  # Google News appends " - Outlet Name"
            title = re.sub(r"\s+-\s+[^-]+$", "", title)
        link = e.get("link", "")
        if not title or not link or title in seen:
            continue
        seen.add(title)
        t = e.get("published_parsed") or e.get("updated_parsed")
        ts = calendar.timegm(t) if t else now
        if ts < cutoff or ts > now + 3600:
            continue
        items.append(dict(
            id=hashlib.sha1(link.encode()).hexdigest()[:12],
            title=title,
            summary="" if via_google else clean(e.get("summary", "")),
            link=link,
            source=source["name"],
            lean=source["lean"],
            beat=source["beat"],
            ts=int(ts),
        ))
    return source["name"], items


def fetch_all():
    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(fetch_source, SOURCES))
    articles = []
    for name, items in results:
        print(f"  {name:<20} {len(items):>3} articles")
        articles += items
    return articles
