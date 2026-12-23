"""Build the public index and a file:// compatible data bundle."""
import json
from radar import ROOT, DATA, articles, read_json, sources, write_json

def build():
    items = sorted(articles(), key=lambda a: (a.get("published_at") or "", a["captured_at"]), reverse=True)
    for a in items:
        a["ai_analysis"] = read_json(DATA / "analyses" / (a["id"] + ".json"))
    profiles = {}
    for kind in ("people", "institutions", "topics"):
        profiles[kind] = {}
        for path in sorted((DATA / kind).glob("*.md")):
            profiles[kind][path.stem] = path.read_text(encoding="utf-8")
    payload = {"sources": sources(), "articles": items,
               "samples": read_json(DATA / "samples" / "articles.json", []),
               "status": read_json(DATA / "collection-status.json", {"sources": {}}),
               "metrics": read_json(DATA / "metrics" / "metrics.json", []), "profiles": profiles}
    write_json(DATA / "articles-index.json", items)
    target = ROOT / "assets" / "js" / "data.js"
    target.parent.mkdir(parents=True, exist_ok=True)
    content = "window.RADAR_DATA = " + json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c") + ";\n"
    if not target.exists() or target.read_text(encoding="utf-8") != content:
        target.write_text(content, encoding="utf-8", newline="\n")

if __name__ == "__main__":
    build()

