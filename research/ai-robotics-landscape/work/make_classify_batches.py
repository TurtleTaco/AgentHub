#!/usr/bin/env python3
"""Write compact company cards for ontology classification.

Usage: make_classify_batches.py BATCH_SIZE [--only-unclassified]
Writes work/classify/c###.json (lists of compact cards) and prints the batch index as JSON.
"""
import json, os, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
size = int(sys.argv[1])
only_new = "--only-unclassified" in sys.argv
comp = json.load(open(os.path.join(ROOT, "data", "companies.json")))
done = set()
cpath = os.path.join(ROOT, "data", "classification.json")
if only_new and os.path.exists(cpath):
    done = set(json.load(open(cpath)).keys())
cards = []
for r in comp:
    if r["id"] in done:
        continue
    cards.append({
        "id": r["id"],
        "name": r.get("name"),
        "one_liner": r.get("one_liner"),
        "focus": r.get("focus_areas") or [],
        "problems": r.get("target_problems") or [],
        "products": [f"{p.get('name')} ({p.get('category', '')})" for p in (r.get("products") or [])][:10],
        "industries": r.get("industries_served") or [],
        "type": r.get("company_type"),
    })
os.makedirs(os.path.join(ROOT, "work", "classify"), exist_ok=True)
prefix = "n" if only_new else "c"
for f in glob.glob(os.path.join(ROOT, "work", "classify", f"{prefix}*.json")):
    os.remove(f)
idx = []
for i in range(0, len(cards), size):
    bid = f"{prefix}{len(idx) + 1:03d}"
    json.dump(cards[i:i + size], open(os.path.join(ROOT, "work", "classify", f"{bid}.json"), "w"), ensure_ascii=False)
    idx.append({"id": bid, "n": len(cards[i:i + size])})
print(json.dumps(idx, separators=(",", ":")))
