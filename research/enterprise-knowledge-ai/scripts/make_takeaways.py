#!/usr/bin/env python3
"""Compute short [bold, text] takeaways from data/companies.json -> data/takeaways.json.
Run after build_dataset.py, then run build_dataset.py again to embed them."""
import json, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, "data", "companies.json")))
M = json.load(open(os.path.join(ROOT, "ontology", "mindmap.json")))
O = json.load(open(os.path.join(ROOT, "ontology", "ontology.json")))
dom = {d["id"]: d for d in M["domains"]}
catname = {c["id"]: c["name"] for d in O["domains"] for c in d["categories"]}
n = len(C)
pct = lambda k: round(100 * k / n)

active = sorted(M["domains"], key=lambda d: -d["count"])
prim = sorted(M["domains"], key=lambda d: -d["primary_count"])
cap = collections.Counter(s for c in C for s in (c.get("captures") or []))
docs = cap.get("Documents & content", 0)
flow_people = sum(1 for c in C if {"Workflows & screen activity", "People / tacit expertise"} & set(c.get("captures") or []))
acq = [c for c in C if c.get("status") == "acquired" and c.get("parent")]
by_parent = collections.Counter(c["parent"].split(" (")[0] for c in acq)
top_acq = ", ".join(f"{p} ({k})" for p, k in by_parent.most_common(4))
reg = collections.Counter(c["region"] for c in C)
thin = sorted([r for r in M["catRows"] if r["players"] > 0], key=lambda r: r["players"])[:3]
crowd = sorted(M["catRows"], key=lambda r: -r["players"])[:3]
funnel = M["verra"]["funnel"]
new = sum(1 for c in C if isinstance(c.get("founded"), int) and c["founded"] >= 2023)
multi = sum(1 for c in C if len(c.get("domains") or []) >= 3)

T = [
    [f"{n} companies, 10 jobs.", "Capture knowledge (workflows, people, conversations), structure it (graphs, memory), then put it to work (search, answers, agents)."],
    [f"{active[0]['name']} is the widest layer.", f"{active[0]['count']} companies touch it: the shared plumbing under most products."],
    [f"{prim[0]['name']} is the busiest main focus.", f"{prim[0]['primary_count']} companies lead with it."],
    ["Documents dominate; tacit know-how is thin.", f"{pct(docs)}% capture from documents, only {pct(flow_people)}% from workflows or people."],
    ["Crowded middle.", f"Most players: {', '.join(catname[r['id']] for r in crowd)}. 1 in {round(n / max(multi, 1))} companies spans 3+ domains."],
    ["White space.", f"Fewest players: {', '.join(catname[r['id']] for r in thin)}."],
    ["Incumbents are buying in.", f"{len(acq)} acquired companies in the set. Top buyers: {top_acq}."],
    ["Verra's exact niche is tiny.", f"{len(funnel[0]['cids'])} answer from company knowledge; {len(funnel[2]['cids'])} also draft deliverables for services firms; {len(funnel[3]['cids'])} do it inside Office."],
    ["US-led, Europe second.", f"{pct(reg['North America'])}% North America, {pct(reg['Europe'])}% Europe, {pct(reg['Asia-Pacific'])}% Asia-Pacific."],
    ["A new wave since 2023.", f"{new} companies with a known founding year started in 2023 or later."],
]
json.dump(T, open(os.path.join(ROOT, "data", "takeaways.json"), "w"), indent=1, ensure_ascii=False)
for t in T:
    print("-", t[0], t[1])
