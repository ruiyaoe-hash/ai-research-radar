"""Collect configured public RSS/Atom feeds independently."""
import email.utils
import sys
import urllib.error
import urllib.request
from datetime import timezone
import feedparser
from radar import DATA, add_unique, articles, make_article, normalize_url, now, read_json, save_articles, sources, write_json

def feed_date(entry):
    for field in ("published_parsed",):
        value = entry.get(field)
        if value:
            import calendar
            from datetime import datetime
            return datetime.fromtimestamp(calendar.timegm(value), timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    return None

def collect():
    items = articles()
    status = read_json(DATA / "collection-status.json", {"sources": {}})
    status.setdefault("sources", {})
    for source in sources():
        if source.get("status") != "active" or not source.get("feed_url"):
            continue
        sid = source["id"]
        previous = status["sources"].get(sid, {})
        stamp = now()
        result = {"checked_at": stamp, "last_success_at": previous.get("last_success_at")}
        try:
            headers = {"User-Agent": "AIResearchRadar/0.1 (public feed reader)"}
            if previous.get("etag"):
                headers["If-None-Match"] = previous["etag"]
            if previous.get("last_modified"):
                headers["If-Modified-Since"] = previous["last_modified"]
            req = urllib.request.Request(source["feed_url"], headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=25) as response:
                    body = response.read(5_000_001)
                    if len(body) > 5_000_000:
                        raise ValueError("feed exceeds 5 MB")
                    result["etag"] = response.headers.get("ETag")
                    result["last_modified"] = response.headers.get("Last-Modified")
            except urllib.error.HTTPError as exc:
                if exc.code != 304:
                    raise
                result.update(previous)
                result.update(checked_at=stamp, last_success_at=stamp, state="unchanged", added=0)
                status["sources"][sid] = result
                continue
            feed = feedparser.parse(body)
            if not feed.entries and feed.get("bozo"):
                raise ValueError("invalid feed")
            count = 0
            for entry in feed.entries:
                url = normalize_url(entry.get("link"))
                if not url:
                    continue
                # URL identity also deduplicates entries when feed GUIDs change.
                key = "url:" + url
                a = make_article(source, url, entry.get("title"), feed_date(entry), stamp,
                                 entry.get("summary", ""), "website", source.get("content_type", "article"), key)
                a["author"] = entry.get("author") or source["name"]
                a["feed_guid"] = entry.get("id")
                count += add_unique(items, a)
            result.update(state="ok", last_success_at=stamp, added=count)
            print(sid, "added", count)
        except Exception as exc:
            result.update(state="error", error=type(exc).__name__)
            print(sid, "collection failed:", type(exc).__name__, file=sys.stderr)
        status["sources"][sid] = result
    status["last_run_at"] = now()
    save_articles(items)
    write_json(DATA / "collection-status.json", status)

if __name__ == "__main__":
    collect()

