#!/usr/bin/env python3
"""Write compact inputs for the white-space and domain-brief agents.

Outputs:
  work/landscape_brief.md   - headline numbers, every ontology node with counts/funding/new-entrant share,
                              crowded / sparse nodes, domain x layer overlap matrix
  work/company_lines.txt    - one line per company: name | country | stage | funding | tags | one-liner | angle
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, *p)
onto = json.load(open(D("data", "ontology.json")))
st = json.load(open(D("data", "stats.json")))
comp = {c["id"]: c for c in json.load(open(D("data", "companies.json")))}
cls = json.load(open(D("data", "classification.json")))
N = st["nodes"]
h = st["headline"]

L = [f"# AI + robotics landscape brief (data as of 2026-12)",
     f"- companies: {h['companies']} (classified {h['classified']}), countries: {h['countries']}",
     f"- private capital raised (known rounds only): ${h['private_funding_usd_b']}B; founded 2022+: {h['founded_2022_plus']}",
     f"- top countries: " + ", ".join(f"{c} {n}" for c, n in h["by_country"][:12]),
     f"- stages: " + ", ".join(f"{s} {n}" for s, n in h["by_stage"]),
     "", "## Ontology nodes: count | private funding $M | share founded 2022+"]
for f in onto["facets"]:
    L.append(f"### facet {f['id']}: {f['question']}")
    for n in f["nodes"]:
        x = N[n["id"]]
        L.append(f"- {n['id']} {n['label']}: {x['count']} cos | ${x['funding_usd_m']:.0f}M | new {x['founded_2022_plus']}")
        for c in n["children"]:
            y = N[c["id"]]
            top = ", ".join(comp[i]["name"] for i in y["top"][:4])
            L.append(f"  - {c['id']} {c['label']}: {y['count']} | ${y['funding_usd_m']:.0f}M | new {y['founded_2022_plus']} | e.g. {top}")
L += ["", "## Most crowded level-2 nodes"] + [f"- {i} {N[i]['label']}: {N[i]['count']}" for i in st["crowded_l2"]]
L += ["", "## Sparse level-2 nodes (<=5 companies)"] + [f"- {i} {N[i]['label']}: {N[i]['count']}" for i in st["sparse_l2"]]
m = st["matrices"]["domain_x_layer"]
L += ["", "## Domain (rows) x layer (cols) company counts", "cols: " + " | ".join(N[c]["label"] for c in m["cols"])]
for i, r in enumerate(m["rows"]):
    L.append(f"- {N[r]['label']}: " + " | ".join(str(v) for v in m["values"][i]))
open(D("work", "landscape_brief.md"), "w").write("\n".join(L))

with open(D("work", "company_lines.txt"), "w") as f:
    for cid, c in sorted(comp.items(), key=lambda kv: kv[1]["name"].lower()):
        r = cls.get(cid, {})
        tags = ",".join((r.get("domains") or [])[:2] + (r.get("layers") or [])[:2] + (r.get("problems") or [])[:2])
        fund = f"${c['total_funding_usd_m']:.0f}M" if c.get("total_funding_usd_m") else "-"
        f.write(f"{c['name']} | {c.get('hq_country')} | {c.get('stage_group')} | {fund} | {tags} | {c.get('one_liner', '')[:140]} | {r.get('unique_angle', '')}\n")
print(len(L), "brief lines;", len(comp), "company lines")
