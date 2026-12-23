"""Validate source and article data without modifying it."""
from radar import articles, normalize_url, sources, validate_article

def validate():
    errors = []
    ids = set()
    for s in sources():
        if not s.get("id") or s["id"] in ids:
            errors.append("duplicate or missing source ID")
        ids.add(s.get("id"))
        if s.get("feed_url") and not normalize_url(s["feed_url"]):
            errors.append("invalid feed URL: " + str(s.get("id")))
        if not s.get("feed_url") and s.get("feed_status") != "needs_verification":
            errors.append("missing feed status: " + str(s.get("id")))
    seen = set()
    for a in articles():
        fields = validate_article(a)
        if fields or a.get("source_id") not in ids:
            errors.append(str(a.get("id")) + ": invalid article " + str(fields))
        if a.get("dedupe_key") in seen:
            errors.append("duplicate: " + str(a.get("dedupe_key")))
        seen.add(a.get("dedupe_key"))
    return errors

if __name__ == "__main__":
    errors = validate()
    for error in errors:
        print(error)
    if errors:
        raise SystemExit(1)
    print("Data validation passed")

