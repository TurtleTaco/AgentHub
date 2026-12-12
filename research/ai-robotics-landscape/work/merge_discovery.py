#!/usr/bin/env python3
"""Merge discovery sweep outputs (from workflow journals) into a deduplicated candidate list.

Usage: merge_discovery.py OUT_JSON JOURNAL_OR_RAWJSON [...]
Each input may be a workflow journal.jsonl (agent results are pulled out of it)
or a raw .json file already holding {"label":..., "companies":[...]} records.
"""
import json, re, sys, os
from urllib.parse import urlparse

STOP = {"inc", "ltd", "llc", "co", "corp", "corporation", "gmbh", "ag", "sa", "sas", "bv", "plc",
        "technologies", "technology", "tech", "robotics", "robotic", "robot", "robots", "ai",
        "labs", "lab", "systems", "system", "the", "company", "group", "holdings", "limited",
        "automation", "intelligent", "co.,", "pte", "oy", "ab", "as", "srl", "spa", "kk"}


def norm_name(n):
    n = n.lower()
    n = re.sub(r"\(.*?\)", " ", n)          # drop parentheticals e.g. "(formerly X)"
    n = n.replace("&", " and ")
    n = re.sub(r"[^a-z0-9一-鿿 ]+", " ", n)
    toks = [t for t in n.split() if t not in STOP]
    key = "".join(toks)
    return key or re.sub(r"[^a-z0-9]", "", n.lower())


def domain(url):
    if not url:
        return ""
    u = url if "://" in url else "https://" + url
    try:
        h = urlparse(u).netloc.lower()
    except Exception:
        return ""
    h = h.split(":")[0]
    if h.startswith("www."):
        h = h[4:]
    # ignore aggregator / news domains accidentally put in website
    bad = ("linkedin.", "crunchbase.", "twitter.", "x.com", "techcrunch.", "therobotreport.",
           "wikipedia.", "36kr.", "github.", "youtube.", "medium.", "pitchbook.", "tracxn.")
    if any(b in h for b in bad):
        return ""
    return h


def iter_results(path):
    if path.endswith(".jsonl"):
        labels = {}
        with open(path) as f:
            for line in f:
                try:
                    rec = json.loads(line)
                except Exception:
                    continue
                if rec.get("type") == "started":
                    labels[rec.get("key")] = rec.get("label", "")
                res = None
                for k in ("result", "value", "output", "data"):
                    if isinstance(rec.get(k), dict) and "companies" in rec[k]:
                        res = rec[k]
                        break
                if res is None:
                    continue
                yield labels.get(rec.get("key"), rec.get("label", "")), res
    else:
        with open(path) as f:
            data = json.load(f)
        items = data if isinstance(data, list) else [data]
        for it in items:
            yield it.get("label", os.path.basename(path)), it


def main():
    out = sys.argv[1]
    merged = {}
    dom_index = {}
    raw_total = 0
    per_label = {}
    for p in sys.argv[2:]:
        for label, res in iter_results(p):
            seg = label.split(":", 1)[-1] if label else "unknown"
            per_label[seg] = per_label.get(seg, 0) + len(res.get("companies", []))
            for c in res.get("companies", []):
                name = (c.get("name") or "").strip()
                if not name:
                    continue
                raw_total += 1
                k = norm_name(name)
                d = domain(c.get("website", ""))
                if k not in merged and d and d in dom_index:
                    k = dom_index[d]
                rec = merged.setdefault(k, {"key": k, "name": name, "aliases": [], "segments": [],
                                            "website": "", "hq_city": "", "hq_country": "", "founded": "",
                                            "focus": [], "funding_hints": [], "employees_hints": [], "sources": []})
                if name != rec["name"] and name not in rec["aliases"]:
                    rec["aliases"].append(name)
                if seg not in rec["segments"]:
                    rec["segments"].append(seg)
                for fld in ("website", "hq_city", "hq_country", "founded"):
                    if not rec[fld] and c.get(fld):
                        rec[fld] = c[fld].strip()
                for src, dst in (("focus", "focus"), ("funding_hint", "funding_hints"),
                                 ("employees_hint", "employees_hints"), ("source", "sources")):
                    v = (c.get(src) or "").strip()
                    if v and v not in rec[dst] and len(rec[dst]) < 4:
                        rec[dst].append(v)
                if d:
                    dom_index.setdefault(d, k)
    recs = sorted(merged.values(), key=lambda r: r["name"].lower())
    with open(out, "w") as f:
        json.dump(recs, f, ensure_ascii=False, indent=1)
    print(json.dumps({"raw_records": raw_total, "unique": len(recs), "per_segment_raw": per_label}, indent=1))


if __name__ == "__main__":
    main()
