"""Import Grok JSONL files. Invalid lines are reported without stopping the batch."""
import json
from radar import DATA, add_unique, articles, make_article, normalize_url, save_articles, sources, timestamp, x_post_id

def convert(record, source_map):
    if record.get("schema_version") != "1.0" or record.get("platform") != "x":
        raise ValueError("unsupported schema or platform")
    handle = str(record.get("author_handle") or "").lstrip("@").lower()
    source = source_map.get(handle)
    if not source:
        raise ValueError("unknown or inactive author")
    url = normalize_url(record.get("url"))
    if not url or not (url.startswith("https://x.com/") or url.startswith("https://twitter.com/")):
        raise ValueError("invalid X URL")
    extracted = x_post_id(url)
    supplied = str(record.get("post_id") or "")
    if supplied and (not supplied.isdigit() or (extracted and supplied != extracted)):
        raise ValueError("post ID mismatch")
    post_id = extracted or supplied
    published = timestamp(record.get("published_at"))
    captured = timestamp(record.get("captured_at"))
    if not captured or (record.get("published_at") and not published) or not record.get("text"):
        raise ValueError("invalid timestamp or empty text")
    key = "x:" + post_id if post_id else "url:" + url
    a = make_article(source, url, record["text"], published, captured, record["text"], "x",
                     "thread" if record.get("thread_id") else "post", key)
    a.update(author=record.get("author_name") or source["name"], post_id=post_id or None,
             id_quality="original" if post_id else "derived", thread_id=record.get("thread_id"),
             thread_position=record.get("thread_position"), post_type=record.get("post_type"),
             quoted_post=record.get("quoted_post"), reply_to_post_id=record.get("reply_to_post_id"),
             links=record.get("links") or [], media=record.get("media") or [],
             engagement=record.get("engagement") or {}, raw_text_ref=None)
    return a

def ingest():
    items = articles()
    lookup = {s["x_handle"].lower(): s for s in sources()
              if s.get("status") == "active" and s.get("x_handle") and s.get("x_verified", True)}
    added = rejected = 0
    for path in sorted((DATA / "inbox" / "x").glob("*.jsonl")):
        for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
                if not isinstance(record, dict):
                    raise ValueError("record must be an object")
                added += add_unique(items, convert(record, lookup))
            except (ValueError, TypeError) as exc:
                rejected += 1
                print(path.name, "line", number, "skipped:", str(exc))
    save_articles(items)
    print("X imported", added, "rejected", rejected)
    return added, rejected

if __name__ == "__main__":
    ingest()

