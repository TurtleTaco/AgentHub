#!/usr/bin/env python3
"""Assemble data/insights.json from agent journals in raw/insights/.

- domains-*.jsonl   : domain briefs (labels brief:*) and headline findings (label overview)
- lenses-*.jsonl    : white-space lens chains (propose:* / challenge:*) -> data/whitespace_lenses.json
- synth-*.jsonl     : ranked white-space synthesis (label synth)
Method steps and caveats are computed from data files.
"""
import glob, html, json, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, *p)


def unesc(x):
    if isinstance(x, str):
        return html.unescape(x)
    if isinstance(x, list):
        return [unesc(v) for v in x]
    if isinstance(x, dict):
        return {k: unesc(v) for k, v in x.items()}
    return x


def results(pattern):
    for p in sorted(glob.glob(D("raw", "insights", pattern))):
        labels = {}
        for line in open(p):
            r = json.loads(line)
            if r.get("type") == "started":
                labels[r["key"]] = r.get("label", "")
            elif r.get("type") == "result" and isinstance(r.get("result"), dict):
                yield labels.get(r["key"], ""), unesc(r["result"])


ins = {}
if os.path.exists(D("data", "insights.json")):
    ins = json.load(open(D("data", "insights.json")))

doms, over = {}, None
for lab, res in results("domains-*.jsonl"):
    if lab.startswith("brief:"):
        for d in res.get("domains", []):
            doms[d["id"]] = d
    elif lab == "overview":
        over = res
onto = json.load(open(D("data", "ontology.json")))
order = [n["id"] for f in onto["facets"] if f["id"] == "domain" for n in f["nodes"]]
if doms:
    ins["domains"] = [doms[i] for i in order if i in doms]
if over:
    ins["overview"] = over

lenses = {}
for lab, res in results("lenses-*.jsonl"):
    kind, _, key = lab.partition(":")
    lenses.setdefault(key, {})[kind] = res
if lenses:
    json.dump(lenses, open(D("data", "whitespace_lenses.json"), "w"), ensure_ascii=False, indent=1)
for lab, res in results("synth-*.jsonl"):
    if lab == "archetypes":
        ins["archetypes"] = res.get("archetypes", [])
    if lab == "synth":
        if "archetypes" in res:
            ins["archetypes"] = res.pop("archetypes")
        ins["whitespace"] = res

comp = json.load(open(D("data", "companies.json")))
stats = json.load(open(D("data", "stats.json")))
n = len(comp)
st = collections.Counter(c["status"] for c in comp)
fund = sum(1 for c in comp if c.get("total_funding_usd_m"))
emp = sum(1 for c in comp if c.get("employee_bucket") not in (None, "Unknown"))
ver = sum(1 for c in comp if (c.get("verification") or {}).get("verdict") in ("confirmed", "corrected", "restore"))
chk = sum(1 for c in comp if (c.get("verification") or {}).get("verdict") in ("confirmed", "corrected", "restore", "unverifiable"))
founded = sum(1 for c in comp if c.get("founded"))
nodes = sum(len(f["nodes"]) + sum(len(x.get("children", [])) for x in f["nodes"]) for f in onto["facets"])
ins["method"] = {
    "steps": [
        "Discovery: 28 segment sweeps by parallel web-research agents, plus a funding-news sweep (2,819 raw names, 1,867 unique).",
        "Gap-fill: 2 rounds of gap hunters given the known-name list (+445, then +418 new names).",
        f"Profiling: batches of 12 companies researched on the web: HQ, founding year, funding, headcount, products, target problems ({n:,} companies kept).",
        f"Fact-check: the first 101 batches were challenged by a second agent ({chk:,} records checked, {ver:,} confirmed or corrected). Skipped after that to save time.",
        f"Ontology: 3 independent proposals, merged, stress-tested twice, then finalized: 3 facets, {nodes} nodes.",
        f"Classification: each company tagged with up to 3 nodes per facet, plus its unique angle ({stats['headline']['classified']:,} classified).",
        "Statistics: counts, funding, overlap matrices, crowded and sparse nodes computed in code, not by agents.",
        "White space: 6 strategic lenses, each attacked by a competitor-hunting agent, then one ranked synthesis.",
    ],
    "caveats": [
        f"Funding amount known for {fund / n:.0%} of companies; capital totals exclude public companies and corporate units.",
        f"Headcount known for {emp / n:.0%}; most figures are estimates.",
        f"Founding year known for {founded / n:.0%}.",
        f"Only {chk / n:.0%} of records went through the fact-check pass; the rest are single-pass web profiles.",
        f"{st.get('not_profiled', 0)} companies carry discovery-level data only: profiling was blocked or failed.",
        "The long tail is not exhausted: the last gap round still found 418 new names.",
        "Snapshot as of December 2026. Rounds, valuations and headcounts move fast.",
    ],
}
json.dump(ins, open(D("data", "insights.json"), "w"), ensure_ascii=False, indent=1)
print("domains", len(ins.get("domains", [])), "overview", bool(ins.get("overview")), "lenses", len(lenses),
      "whitespace", len((ins.get("whitespace") or {}).get("ranked", [])))
