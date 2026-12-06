#!/usr/bin/env python3
"""Validate raw/profiles/*.json against the batch inputs and the ontology vocabularies.

Reports per batch: missing cids, invalid enum values, unknown category ids, and counts of
out-of-scope / low-confidence entries. Writes nothing.
"""
import json, glob, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
onto_path = os.path.join(ROOT, "ontology", "ontology.json")
if not os.path.exists(onto_path):
    onto_path = os.path.join(ROOT, "ontology", "ontology_v1_draft.json")
O = json.load(open(onto_path))
CATS = {c["id"] for d in O["domains"] for c in d["categories"]}
VOC = {"captures": set(O["sources"]), "customers": set(O["customers"]), "surfaces": set(O["surfaces"]), "deployment": set(O["deployment"])}
MODELS = {m["id"] for m in O["models"]}
STAGES = {"Bootstrapped", "Pre-seed/Seed", "Series A", "Series B", "Series C", "Series D+", "Growth/PE", "Public", "Subsidiary/Acquired", "Unknown"}
EMPS = {"1-10", "11-50", "51-200", "201-500", "501-1000", "1001-5000", "5001+", "Unknown"}

tot = collections.Counter()
gaps = []
for bf in sorted(glob.glob(os.path.join(ROOT, "raw", "batches", "p*.json"))):
    name = os.path.basename(bf)
    want = {x["cid"] for x in json.load(open(bf))}
    pf = os.path.join(ROOT, "raw", "profiles", name)
    if not os.path.exists(pf):
        print(f"{name}: no output yet")
        continue
    try:
        rows = json.load(open(pf))
    except Exception as e:
        print(f"{name}: INVALID JSON ({e})")
        continue
    got = {r.get("cid") for r in rows}
    bad = collections.Counter()
    for r in rows:
        if r.get("scope") == "out":
            tot["out"] += 1
            continue
        tot["kept"] += 1
        tot["conf_" + str(r.get("confidence"))] += 1
        if r.get("stage") not in STAGES: bad["stage"] += 1
        if r.get("employees_bin") not in EMPS: bad["employees_bin"] += 1
        if r.get("model") not in MODELS: bad["model"] += 1
        if r.get("primary") not in CATS: bad["primary"] += 1
        bad["categories"] += sum(1 for c in r.get("categories") or [] if c not in CATS)
        for k, v in VOC.items():
            bad[k] += sum(1 for x in r.get(k) or [] if x not in v)
        if not r.get("products"): bad["no_products"] += 1
        if r.get("ontology_gap"): gaps.append((r.get("name"), r["ontology_gap"]))
    bad = {k: v for k, v in bad.items() if v}
    print(f"{name}: {len(rows)}/{len(want)} rows, missing {len(want - got)}, extra {len(got - want)}, issues {bad or '-'}")
print(dict(tot))
print(f"ontology gaps flagged: {len(gaps)}")
for g in gaps[:80]:
    print("  ", g)
