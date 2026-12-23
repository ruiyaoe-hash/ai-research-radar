"""Shared storage, normalization and validation for the radar."""
import hashlib
import json
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

def read_json(path, default=None):
    path = Path(path)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default

def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if not path.exists() or path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8", newline="\n")

def timestamp(value):
    if not value or not isinstance(value, str):
        return None
    try:
        d = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        if d.tzinfo is None:
            return None
        return d.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    except ValueError:
        return None

def normalize_url(value):
    if not isinstance(value, str):
        return ""
    try:
        u = urlsplit(value.strip())
        if u.scheme.lower() not in ("http", "https") or not u.hostname or u.username or u.password:
            return ""
        host = u.netloc.lower()
        if u.hostname.lower() in ("twitter.com", "www.twitter.com", "www.x.com"):
            host = "x.com"
        query = [(k, v) for k, v in parse_qsl(u.query, keep_blank_values=True)
                 if not k.lower().startswith("utm_") and k.lower() not in ("fbclid", "gclid")]
        return urlunsplit((u.scheme.lower(), host, u.path.rstrip("/") or "/", urlencode(sorted(query)), ""))
    except ValueError:
        return ""

def stable_id(key):
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:24]

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden += 1
    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.hidden:
            self.hidden -= 1
    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)

def plain(value, limit=500):
    p = TextExtractor()
    p.feed(str(value or ""))
    return " ".join(" ".join(p.parts).split())[:limit]

def sources():
    return read_json(DATA / "sources.json", [])

def articles():
    out = []
    for path in sorted((DATA / "articles").glob("*.json")):
        out.extend(read_json(path, []))
    return out

def save_articles(items):
    groups = {}
    for item in items:
        month = (item.get("published_at") or item["captured_at"])[:7]
        groups.setdefault(month, []).append(item)
    for month, group in groups.items():
        write_json(DATA / "articles" / (month + ".json"), sorted(group, key=lambda x: x["id"]))

def make_article(source, url, title, published_at, captured_at, excerpt, platform, content_type, key):
    return {
        "id": stable_id(key), "source_id": source["id"], "source_name": source["name"],
        "source_kind": source["kind"], "platform": platform, "content_type": content_type,
        "title": plain(title, 240) or "Untitled", "url": url, "author": source["name"],
        "published_at": published_at, "captured_at": captured_at,
        "text_excerpt": plain(excerpt), "raw_text_ref": None,
        "research_domains": source.get("research_domains", []), "importance": None,
        "evidence_type": None, "tags": [], "thread_id": None, "dedupe_key": key,
        "sample": False
    }

def validate_article(a):
    errors = []
    for field in ("id", "source_id", "source_name", "source_kind", "platform", "content_type",
                  "title", "url", "captured_at", "dedupe_key"):
        if not isinstance(a.get(field), str) or not a[field]:
            errors.append(field)
    if not normalize_url(a.get("url")):
        errors.append("url")
    if not timestamp(a.get("captured_at")):
        errors.append("captured_at")
    if a.get("published_at") and not timestamp(a["published_at"]):
        errors.append("published_at")
    return errors

def add_unique(items, article):
    if any(a["dedupe_key"] == article["dedupe_key"] or
           normalize_url(a["url"]) == normalize_url(article["url"]) for a in items):
        return False
    items.append(article)
    return True

def x_post_id(url):
    try:
        u = urlsplit(url)
        if (u.hostname or "").lower() not in ("x.com", "twitter.com", "www.x.com", "www.twitter.com"):
            return None
        m = re.search(r"/status/(\d+)(?:/|$)", u.path)
        return m.group(1) if m else None
    except ValueError:
        return None

