#!/usr/bin/env python3
"""Map agents' ontology_gap notes onto the refined ontology (v1).

Reads raw/profiles/*.json, matches each ontology_gap text against keyword rules and writes
data/overrides.json: {cid: {"primary": new_cat, "add_categories": [...]}}. Gaps that match no
rule are printed so the ontology can be extended. Manual overrides in data/overrides_manual.json
(same shape) are merged on top.
"""
import json, glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = [  # (regex on gap text, category, make primary)
    (r"twin|clone|digital (copy|double)|in their voice", "PEOPLE.twins", True),
    (r"expert[- ]system|codified expert|rule[- ]based|neuro-symbolic|rules? (and|&) policy|reasoning engine", "PEOPLE.rules", True),
    (r"relationship intel|network graph|who[- ]knows[- ]whom|relationship graph", "CONV.relations", True),
    (r"oversharing|need-to-know|access governance|ai (data )?security|ai firewall|permission-aware|guardrail", "MEM.govern", True),
    (r"research repositor|user research|ux research|feedback|roadmap|voice of (the )?customer", "CONV.voc", True),
    (r"\bsre\b|incident|on-?call|observability", "VERT.code", True),
    (r"real estate|property|propert(y|ies)", "VERT.finance", True),
    (r"federated quer|data-access layer|live data access", "MEM.connect", True),
    (r"sovereign|national (model|llm|lab)", "SEARCH.private", True),
]

out, unmatched = {}, []
for f in sorted(glob.glob(os.path.join(ROOT, "raw", "profiles", "*.json"))):
    for r in json.load(open(f)):
        gap = r.get("ontology_gap")
        if not gap or r.get("scope") == "out":
            continue
        hit = next(((cat, prim) for rx, cat, prim in RULES if re.search(rx, gap, re.I)), None)
        if not hit:
            unmatched.append((r.get("cid"), r.get("name"), gap))
            continue
        cat, prim = hit
        o = out.setdefault(r["cid"], {"add_categories": []})
        o["add_categories"].append(cat)
        if prim:
            o["primary"] = cat
man_path = os.path.join(ROOT, "data", "overrides_manual.json")
if os.path.exists(man_path):
    for cid, o in json.load(open(man_path)).items():
        cur = out.setdefault(cid, {"add_categories": []})
        cur["add_categories"] += o.get("add_categories", [])
        cur.update({k: v for k, v in o.items() if k != "add_categories"})
json.dump(out, open(os.path.join(ROOT, "data", "overrides.json"), "w"), indent=1, ensure_ascii=False)
print(f"overrides: {len(out)}  unmatched gaps: {len(unmatched)}")
for u in unmatched:
    print("  ", u)
