#!/usr/bin/env python3
"""Discovery agents shared one scratch folder and some overwrote each other's files.
This sweeps every company-like record left in scratch files and writes any that are
missing from raw/discovery/*.json into raw/discovery/99-recovered-scratch.json."""
import json, glob, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from merge_discovery import norm_name, norm_domain

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRATCH = sys.argv[1]

known_n, known_d = set(), set()
for f in glob.glob(os.path.join(ROOT, "raw", "discovery", "*.json")):
    if f.endswith("99-recovered-scratch.json"):
        continue
    for r in json.load(open(f)):
        known_n.add(norm_name(r.get("name")))
        if norm_domain(r.get("website")):
            known_d.add(norm_domain(r.get("website")))

def records(path):
    try:
        if path.endswith(".jsonl"):
            return [json.loads(l) for l in open(path) if l.strip()]
        d = json.load(open(path))
        return d if isinstance(d, list) else d.get("companies") or d.get("items") or []
    except Exception:
        return []

out, seen = [], set()
for path in glob.glob(os.path.join(SCRATCH, "**", "*.json*"), recursive=True):
    for r in records(path):
        if not isinstance(r, dict) or not r.get("name") or not (r.get("one_liner") or r.get("segment")):
            continue
        n, d = norm_name(r["name"]), norm_domain(r.get("website"))
        if n in known_n or (d and d in known_d) or n in seen:
            continue
        seen.add(n)
        r = {k: r.get(k) for k in ("name", "website", "one_liner", "segment", "scope", "hq_country", "evidence_url", "notes")}
        r["notes"] = ((r.get("notes") or "") + " [recovered from agent scratch file]").strip()
        out.append(r)
json.dump(out, open(os.path.join(ROOT, "raw", "discovery", "99-recovered-scratch.json"), "w"), indent=1, ensure_ascii=False)
print(f"recovered {len(out)} records not present in discovery files")
for r in out[:40]:
    print("  ", r["name"])
