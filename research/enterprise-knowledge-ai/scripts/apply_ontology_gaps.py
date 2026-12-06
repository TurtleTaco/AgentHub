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
    (r"process[- ]model|bpm|enterprise architecture|digital twin of (the )?organi[sz]ation|operating[- ]model|org[- ]design", "FLOW.model", True),
    (r"(expert|employee|person|individual|people).{0,30}(twin|clone)|(twin|clone).{0,30}(expert|employee|person|individual)|in their voice", "PEOPLE.twins", True),
    (r"computer[- ]vision|camera|video analytics of (work|assembly)", "FLOW.task", False),
    (r"\bbank", "VERT.finance", True),
    (r"expert[- ]system|codified expert|rule[- ]based|neuro-symbolic|rules? (and|&) policy|reasoning engine", "PEOPLE.rules", True),
    (r"crm|system of record built from|relationship intel|network graph|who[- ]knows[- ]whom|relationship graph", "CONV.relations", True),
    (r"oversharing|need-to-know|access governance|ai (data )?security|ai firewall|permission-aware|guardrail", "MEM.govern", True),
    (r"insights? (/|and|&)? ?market[- ]research|insights teams", "CONV.voc", True),
    (r"research repositor|user research|ux research|feedback|roadmap|voice of (the )?customer", "CONV.voc", True),
    (r"\bsre\b|incident|on-?call|observability", "VERT.code", True),
    (r"real estate|property|propert(y|ies)", "VERT.finance", True),
    (r"federated quer|data-access layer|live data access", "MEM.connect", True),
    (r"sovereign|national (model|llm|lab)", "SEARCH.private", True),
    (r"simulation|physics", ["VERT.industrial", "MEM.models"], True),
    (r"insurance|underwriting", "VERT.finance", True),
    (r"mentoring|people-to-people|person-to-person", "PEOPLE.elicit", True),
    (r"compliance (polic|agent)|policy agent|regulations", "APPLY.workers", True),
    (r"(conceptual|business) data model", "DATA.ontology", True),
    (r"contact[- ]cent|agent guidance|agent assist", "KB.support", True),
    (r"brand|terminology", "OUT.brand", True),
    (r"evaluation|hallucination", "MEM.govern", True),
    (r"business rules|decision logic", "PEOPLE.rules", True),
    (r"embedding|rerank", "MEM.rag", True),
    (r"legacy (system|code)|moderni[sz]ation", "VERT.code", True),
    (r"master data|entity resolution|golden record", "DATA.catalog", True),
    (r"requirements", "VERT.industrial", True),
    (r"redaction|de-identification|sensitive-data", "MEM.govern", True),
    (r"speech|audio|conversation-understanding", "MEM.ingest", True),
    (r"opportunity discovery|transformation diagnostic", "FLOW.mining", True),
    (r"content management|document repositor", "KB.wiki", False),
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
        cats = cat if isinstance(cat, list) else [cat]
        o = out.setdefault(r["cid"], {"add_categories": []})
        o["add_categories"] += cats
        if prim:
            o["primary"] = cats[0]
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
