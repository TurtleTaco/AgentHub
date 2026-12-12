#!/usr/bin/env python3
"""Merge classification journals into data/classification.json and compute landscape stats.

Usage: build_stats.py [CLASSIFY_JOURNAL.jsonl ...]
- Classification results already in data/classification.json are kept; new journals add to them.
- Writes data/stats.json: node counts / funding per facet node, overlap matrices,
  sparse (white-space) nodes, crowded nodes, and per-company uniqueness.
"""
import json, os, sys, collections, itertools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, *p)

onto = json.load(open(D("data", "ontology.json")))
comp = {c["id"]: c for c in json.load(open(D("data", "companies.json")))}

l1_of, label, facet_of, children = {}, {}, {}, collections.defaultdict(list)
for f in onto["facets"]:
    for n in f["nodes"]:
        label[n["id"]] = n["label"]
        facet_of[n["id"]] = f["id"]
        for c in n["children"]:
            l1_of[c["id"]] = n["id"]
            label[c["id"]] = c["label"]
            facet_of[c["id"]] = f["id"]
            children[n["id"]].append(c["id"])

cls = {}
if os.path.exists(D("data", "classification.json")):
    cls = json.load(open(D("data", "classification.json")))
    cls = {k: v for k, v in cls.items() if k in comp}
bad = collections.Counter()
for p in sys.argv[1:]:
    labels = {}
    for line in open(p):
        r = json.loads(line)
        if r.get("type") == "started":
            labels[r["key"]] = r.get("label", "")
        elif r.get("type") == "result" and isinstance(r.get("result"), dict) and labels.get(r["key"], "").startswith("classify:"):
            for a in r["result"].get("assignments", []):
                cid = a.get("id")
                if cid not in comp:
                    bad["unknown_company"] += 1
                    continue
                rec = {}
                for fld, pre in (("domains", "d-"), ("layers", "l-"), ("problems", "p-")):
                    ok = []
                    for x in a.get(fld) or []:
                        if x in l1_of and x.startswith(pre):
                            ok.append(x)
                        elif x in children and x.startswith(pre):  # level-1 given: keep as L1-only tag
                            ok.append(x)
                        else:
                            bad[f"bad_{fld}"] += 1
                    rec[fld] = list(dict.fromkeys(ok))[:3]
                rec["unique_angle"] = a.get("unique_angle", "")
                cls[cid] = rec
json.dump(cls, open(D("data", "classification.json"), "w"), ensure_ascii=False, indent=0)

def l1(x):
    return l1_of.get(x, x)

# ---- node stats
node_cos = collections.defaultdict(set)
for cid, r in cls.items():
    for fld in ("domains", "layers", "problems"):
        for x in r[fld]:
            node_cos[x].add(cid)
            node_cos[l1(x)].add(cid)

def money(cids):
    # private + early capital only; public / divisions report market cap, not raised capital
    return round(sum((comp[c].get("total_funding_usd_m") or 0) for c in cids
                     if comp[c].get("stage_group") not in ("Public", "Corporate / division")), 1)

def recent(cids):
    return sum(1 for c in cids if (comp[c].get("founded") or 0) >= 2022)

nodes = {}
for nid in label:
    cs = node_cos.get(nid, set())
    nodes[nid] = {"id": nid, "label": label[nid], "facet": facet_of[nid], "level": 2 if nid in l1_of else 1,
                  "parent": l1_of.get(nid), "count": len(cs), "funding_usd_m": money(cs),
                  "founded_2022_plus": recent(cs),
                  "primary_count": sum(1 for c in cs if any(cls[c][f] and cls[c][f][0] == nid for f in ("domains", "layers", "problems"))),
                  "top": sorted(cs, key=lambda c: -(comp[c].get("total_funding_usd_m") or 0))[:8]}

# ---- overlap matrices at L1
def matrix(fa, fb):
    A = [n["id"] for f in onto["facets"] if f["id"] == fa for n in f["nodes"]]
    B = [n["id"] for f in onto["facets"] if f["id"] == fb for n in f["nodes"]]
    M = [[0] * len(B) for _ in A]
    for cid, r in cls.items():
        ka = {"domain": "domains", "layer": "layers", "problem": "problems"}
        sa = {l1(x) for x in r[ka[fa]]}
        sb = {l1(x) for x in r[ka[fb]]}
        for i, a in enumerate(A):
            if a in sa:
                for j, b in enumerate(B):
                    if b in sb and (fa != fb or i != j):
                        M[i][j] += 1
    return {"rows": A, "cols": B, "values": M}

matrices = {"domain_x_layer": matrix("domain", "layer"), "domain_x_problem": matrix("domain", "problem"),
            "layer_x_problem": matrix("layer", "problem"), "domain_x_domain": matrix("domain", "domain"),
            "layer_x_layer": matrix("layer", "layer")}

# ---- uniqueness: companies whose (primary domain L2, primary layer L2) combo is shared by few
combo = collections.Counter()
for cid, r in cls.items():
    if r["domains"] and r["layers"]:
        combo[(r["domains"][0], r["layers"][0])] += 1
unique_cos = []
for cid, r in cls.items():
    if r["domains"] and r["layers"]:
        k = (r["domains"][0], r["layers"][0])
        if combo[k] == 1:
            unique_cos.append(cid)

l2 = [n for n in nodes.values() if n["level"] == 2]
sparse = sorted([n for n in l2 if n["count"] <= 5], key=lambda n: (n["facet"], n["count"]))
crowded = sorted(l2, key=lambda n: -n["count"])[:25]
hot = sorted([n for n in l2 if n["count"] >= 8], key=lambda n: -n["founded_2022_plus"] / max(1, n["count"]))[:20]

# ---- headline numbers
cs = list(comp.values())
head = {
    "companies": len(cs),
    "classified": len(cls),
    "countries": len({c.get("hq_country") for c in cs if c.get("hq_country") not in (None, "Unknown")}),
    "private_funding_usd_b": round(sum((c.get("total_funding_usd_m") or 0) for c in cs if c.get("stage_group") not in ("Public", "Corporate / division")) / 1000, 1),
    "founded_2022_plus": sum(1 for c in cs if (c.get("founded") or 0) >= 2022),
    "by_country": collections.Counter(c.get("hq_country") for c in cs).most_common(25),
    "by_stage": collections.Counter(c.get("stage_group") for c in cs).most_common(),
    "by_founded": sorted(collections.Counter(c.get("founded") for c in cs if c.get("founded") and c.get("founded") >= 1990).items()),
    "by_employees": collections.Counter(c.get("employee_bucket") for c in cs).most_common(),
    "validation": dict(bad),
}
stats = {"headline": head, "nodes": nodes, "matrices": matrices,
         "sparse_l2": [n["id"] for n in sparse], "crowded_l2": [n["id"] for n in crowded],
         "hot_l2": [n["id"] for n in hot], "unique_combo_companies": unique_cos,
         "combo_counts": [[a, b, n] for (a, b), n in combo.most_common()]}
json.dump(stats, open(D("data", "stats.json"), "w"), ensure_ascii=False, indent=0)
print(json.dumps({"classified": len(cls), "validation": dict(bad), "sparse_l2": len(sparse), "unique_combo_companies": len(unique_cos)}, indent=1))
print("crowded:", [(n["label"], n["count"]) for n in crowded[:12]])
print("sparse:", [(n["label"], n["count"]) for n in sparse[:30]])
