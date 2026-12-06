#!/usr/bin/env python3
"""Split data/candidates.json into profiling batches (raw/batches/pNN.json).

Candidates marked excluded in data/screen_drop.json (list of keys) are skipped.
Batches are grouped by first segment label so each agent sees related companies.
Usage: python3 scripts/make_batches.py [batch_size]
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
size = int(sys.argv[1]) if len(sys.argv) > 1 else 30
cands = json.load(open(os.path.join(ROOT, "data", "candidates.json")))
drop_path = os.path.join(ROOT, "data", "screen_drop.json")
drop = set(json.load(open(drop_path))) if os.path.exists(drop_path) else set()
rows = [c for c in cands if c["key"] not in drop]
rows.sort(key=lambda c: ((c.get("segments") or ["~"])[0].lower(), c["name"].lower()))
out_dir = os.path.join(ROOT, "raw", "batches")
os.makedirs(out_dir, exist_ok=True)
n = 0
for i in range(0, len(rows), size):
    n += 1
    batch = [{"cid": c["key"], "name": c["name"], "aliases": c.get("aliases", []), "website": c.get("website"),
              "one_liners": c.get("one_liners", []), "segments": c.get("segments", []), "hq_country": c.get("hq_country"),
              "evidence_urls": c.get("evidence_urls", []), "notes": c.get("notes", [])} for c in rows[i:i + size]]
    json.dump(batch, open(os.path.join(out_dir, f"p{n:02d}.json"), "w"), indent=1, ensure_ascii=False)
print(f"{len(rows)} candidates ({len(drop)} dropped) -> {n} batches of <= {size}")
