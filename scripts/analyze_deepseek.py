"""Optional, bounded DeepSeek analysis of archived public excerpts."""
import argparse
import json
import os
import time
import urllib.error
import urllib.request
from radar import DATA, articles, now, read_json, write_json

ENUMS = {"content_type": {"experiment","paper","report","benchmark","commentary","interview","product-test","other"},
         "confidence": {"low","medium","high"}}
ARRAYS = ("research_domains","methodology","experimental_conditions","limitations",
          "unverified_or_unclear","counter_evidence_to_seek","historical_connections","open_questions")
SHAPE = {
    "content_type": "other", "research_domains": [], "importance": 1,
    "executive_summary": "不超过120字的中文摘要",
    "key_findings": [{"finding":"发现","claim_type":"author_claim","evidence_in_source":"原文未提供","source_anchor":None}],
    **{k: [] for k in ARRAYS if k != "research_domains"}, "confidence":"low"
}

def validate(a):
    if not isinstance(a, dict):
        return False
    if any(a.get(k) not in v for k,v in ENUMS.items()):
        return False
    if type(a.get("importance")) is not int or not 1 <= a["importance"] <= 5:
        return False
    if not isinstance(a.get("executive_summary"), str) or not a["executive_summary"]:
        return False
    if len(a["executive_summary"]) > 120:
        return False
    if any(not isinstance(a.get(k), list) or any(not isinstance(x,str) for x in a[k]) for k in ARRAYS):
        return False
    findings = a.get("key_findings")
    if not isinstance(findings, list):
        return False
    return all(isinstance(f,dict) and isinstance(f.get("finding"),str)
               and f.get("claim_type") in ("author_claim","reported_fact","ai_interpretation")
               and isinstance(f.get("evidence_in_source"),str)
               and (f.get("source_anchor") is None or isinstance(f.get("source_anchor"),str)) for f in findings)

def request_analysis(article, model, limit):
    content = json.dumps({"title": article["title"], "url": article["url"],
                          "excerpt": article.get("text_excerpt","")[:limit]}, ensure_ascii=False)
    prompt = ("你是研究资料分析员。只依据提供的原文摘录，区分作者主张、报道事实和推断。"
              "不编造数据、方法、引用和历史联系。缺失时写原文未说明或空数组。"
              "厂商自报不等于独立验证。说明局限和待核验问题。"
              "只输出 JSON 对象，字段结构参考以下示例。importance 为1至5，"
              "claim_type 为 author_claim、reported_fact 或 ai_interpretation，"
              "content_type 为 experiment、paper、report、benchmark、commentary、interview、product-test 或 other，"
              "confidence 为 low、medium 或 high。示例：" + json.dumps(SHAPE,ensure_ascii=False))
    body = json.dumps({"model": model, "messages":[{"role":"system","content":prompt},
                       {"role":"user","content":content}], "response_format":{"type":"json_object"},
                       "max_tokens":5000}).encode("utf-8")
    base = os.getenv("DEEPSEEK_BASE_URL","https://api.deepseek.com").rstrip("/")
    req = urllib.request.Request(base + "/chat/completions", data=body, headers={
        "Content-Type":"application/json", "Authorization":"Bearer " + os.environ["DEEPSEEK_API_KEY"]})
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as response:
                result = json.load(response)
            choice = result["choices"][0]
            if choice.get("finish_reason") == "length":
                raise ValueError("truncated response")
            analysis = json.loads(choice["message"]["content"])
            if not validate(analysis):
                raise ValueError("invalid analysis")
            return analysis, result.get("usage") or {}
        except (ValueError, KeyError, IndexError, TypeError, OSError, urllib.error.URLError) as exc:
            last = type(exc).__name__
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError("analysis failed (" + str(last) + ")")

def run(deep_id=None):
    if os.getenv("AI_ANALYSIS_ENABLED","false").lower() != "true" or not os.getenv("DEEPSEEK_API_KEY"):
        print("AI analysis skipped: disabled or key missing")
        return
    model = os.getenv("DEEPSEEK_MODEL","deepseek-flash")
    if deep_id:
        model = os.getenv("DEEPSEEK_DEEP_MODEL","deepseek-v4-pro")
    maximum = max(0, min(100, int(os.getenv("AI_MAX_ITEMS_PER_RUN","5"))))
    limit = max(1, int(os.getenv("AI_MAX_INPUT_CHARS","12000")))
    pending = [a for a in articles() if not a.get("sample") and
               (a["id"] == deep_id if deep_id else not (DATA / "analyses" / (a["id"]+".json")).exists())]
    pending.sort(key=lambda a: (a["content_type"] in ("report","paper","benchmark"), a.get("published_at") or ""), reverse=True)
    count = tokens = failures = 0
    for a in pending[:maximum]:
        try:
            result, usage = request_analysis(a, model, limit)
            result.update(analysis_version="1.0", model=model, analyzed_at=now(), human_review_required=True,
                          input_truncated=len(a.get("text_excerpt","")) > limit)
            write_json(DATA / "analyses" / (a["id"]+".json"), result)
            count += 1
            tokens += int(usage.get("total_tokens") or 0)
        except RuntimeError as exc:
            failures += 1
            print(a["id"], str(exc))
    status = read_json(DATA / "collection-status.json", {})
    status["analysis_run"] = {"at":now(),"model":model,"analyzed":count,"failed":failures,"total_tokens":tokens}
    write_json(DATA / "collection-status.json", status)
    print("Analyzed", count, "failed", failures, "tokens", tokens)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--deep-id", help="Explicit article ID for a single deep analysis")
    run(parser.parse_args().deep_id)

