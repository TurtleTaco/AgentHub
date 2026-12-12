#!/usr/bin/env python3
"""Write short markdown reports into reports/ from data/*.json.

reports/01-landscape-summary.md  headline numbers, findings, biggest / crowded / sparse nodes
reports/02-domains.md            one short card per domain
reports/03-white-space.md        ranked white-space opportunities for the team
reports/04-ontology.md           the full ontology tree with counts
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, *p)
os.makedirs(D("reports"), exist_ok=True)
onto = json.load(open(D("data", "ontology.json")))
stats = json.load(open(D("data", "stats.json")))
ins = json.load(open(D("data", "insights.json")))
comp = {c["id"]: c for c in json.load(open(D("data", "companies.json")))}
N = stats["nodes"]
H = stats["headline"]


def money(m):
    if not m:
        return "–"
    return f"${m / 1000:.1f}B" if m >= 1000 else f"${m:.0f}M"


def names(ids, k=5):
    return ", ".join(comp[i]["name"].split(" (")[0] for i in ids[:k] if i in comp)


facets = {f["id"]: f for f in onto["facets"]}
FN = {"domain": "Domain (where robots work)", "layer": "Stack layer (what they sell)", "problem": "Problem (why customers buy)"}

# ---------------- 01 summary
ov = ins.get("overview", {})
L = [f"# {ov.get('title', 'AI + Robotics landscape')}", "", f"_Snapshot: December 2026 · {H['companies']:,} companies · {H['countries']} countries_", ""]
if ov.get("lead"):
    L += [f"> {ov['lead']}", ""]
L += ["## Key numbers", "", "| Metric | Value |", "|---|---|",
      f"| Companies | {H['companies']:,} |", f"| Countries | {H['countries']} |",
      f"| Private capital in known rounds | ${H['private_funding_usd_b']}B |",
      f"| Founded 2022 or later | {H['founded_2022_plus']:,} |", ""]
if ov.get("findings"):
    L += ["## What stands out", ""] + [f"- {x}" for x in ov["findings"]] + [""]
L += ["## Top countries", "", "| Country | Companies |", "|---|---|"] + [f"| {c} | {n} |" for c, n in H["by_country"][:10]] + [""]
for fid in ("domain", "layer", "problem"):
    L += [f"## {FN[fid]}", "", "| Area | Companies | Private capital | Founded 2022+ | Leaders |", "|---|---:|---:|---:|---|"]
    for n in sorted(facets[fid]["nodes"], key=lambda n: -N[n["id"]]["count"]):
        s = N[n["id"]]
        L.append(f"| {n['label']} | {s['count']} | {money(s['funding_usd_m'])} | {round(100 * s['founded_2022_plus'] / max(1, s['count']))}% | {names(s['top'], 3)} |")
    L.append("")
L += ["## Most crowded sub-areas", "", "| Sub-area | Companies | Private capital |", "|---|---:|---:|"]
L += [f"| {N[i]['label']} | {N[i]['count']} | {money(N[i]['funding_usd_m'])} |" for i in stats["crowded_l2"][:15]] + [""]
L += ["## Thinnest sub-areas (5 or fewer companies)", "", "| Sub-area | Companies |", "|---|---:|"]
L += [f"| {N[i]['label']} | {N[i]['count']} |" for i in stats["sparse_l2"]] + [""]
L += ["## Caveats", ""] + [f"- {c}" for c in ins.get("method", {}).get("caveats", [])] + [""]
open(D("reports", "01-landscape-summary.md"), "w").write("\n".join(L))

# ---------------- 02 domains
L = ["# The 14 application domains", "", "_Plain-language cards. Counts are multi-label: a company can sit in up to 3 domains._", ""]
arch = ins.get("archetypes") or []
if arch:
    L += ["## How the domains group", ""]
    for a in arch:
        lbl = ", ".join(next((n["label"] for n in facets["domain"]["nodes"] if n["id"] == d), d) for d in a.get("domains", []))
        L += [f"- **{a['group']}** ({lbl}): {a['what_unites']}" + (f" _{a['implication']}_" if a.get("implication") else "")]
    L.append("")
for d in ins.get("domains", []):
    node = next(n for n in facets["domain"]["nodes"] if n["id"] == d["id"])
    s = N[d["id"]]
    L += [f"## {node['label']}", "", f"**{d['maturity']}** · {s['count']} companies · {money(s['funding_usd_m'])} private capital", "",
          f"- **What:** {d['what']}", f"- **Why now:** {d['why_now']}",
          f"- **Sub-segments:** {' · '.join(d.get('sub_segments', []))}",
          "- **Hard problems:**"] + [f"  - {p}" for p in d.get("key_problems", [])] + [
          f"- **Leaders:** {', '.join(x.split(' (')[0] for x in d.get('leaders', []))}",
          f"- **Gap:** {d['white_space']}", ""]
open(D("reports", "02-domains.md"), "w").write("\n".join(L))

# ---------------- 03 white space
W = ins.get("whitespace") or {}
L = ["# White space for a data + foundation-model + RL + simulation + robotics team", "",
     "_Goal: avoid head-to-head fights; build for the world after robots are deployed at scale._", ""]
if W.get("lead"):
    L += [f"> {W['lead']}", ""]
if W.get("themes"):
    L += ["_Lenses: trust = trust & assurance, infra = model infrastructure, data = data economy, fleet = fleet aftermath, native = robot-native economy, frontier = under-served domains._", "", "## Themes", ""] + [f"- **{t['name']}:** {t['why']}" for t in W["themes"]] + [""]
if W.get("avoid"):
    L += ["## Avoid head-to-head", ""] + [f"- **{a['area']}:** {a['why']}" for a in W["avoid"]] + [""]
if W.get("ranked"):
    L += ["## Ranked opportunities", "", "| # | Opportunity | Theme | Horizon | Crowding (0-5) | Lenses |", "|---:|---|---|---|---:|---:|"]
    L += [f"| {r['rank']} | {r['title']} | {r.get('theme', '')} | {r.get('horizon', '')} | {r.get('crowdedness', '')} | {len(r.get('lenses', []))} |" for r in W["ranked"]] + [""]
    for r in W["ranked"]:
        L += [f"### {r['rank']}. {r['title']}", "", r["one_liner"], ""] + [f"- {t}" for t in r.get("thesis", [])] + ["",
              f"- **First product:** {r.get('wedge', '')}", f"- **Buyers:** {r.get('customers', '')}",
              f"- **Team edge:** {r.get('why_team', '')}", f"- **Found by lenses:** {', '.join(r.get('lenses', []))}", f"- **Nearest players:** {', '.join(r.get('nearest_players', []))}",
              "- **First 12 months:**"] + [f"  - {t}" for t in r.get("first_12_months", [])] + ["- **Stop if:**"] + [
              f"  - {t}" for t in r.get("kill_criteria", [])] + [""]
open(D("reports", "03-white-space.md"), "w").write("\n".join(L))

# ---------------- 04 ontology
L = ["# Ontology", "", "Three independent lenses. Every company is tagged on all three (up to 3 nodes each).", ""]
for fid in ("domain", "layer", "problem"):
    f = facets[fid]
    L += [f"## {FN[fid]}", "", f"_{f.get('question', '')}_", ""]
    for n in f["nodes"]:
        L.append(f"- **{n['label']}** ({N[n['id']]['count']}): {n.get('definition', '')}")
        for c in n.get("children", []):
            L.append(f"  - {c['label']} ({N[c['id']]['count']})")
    L.append("")
open(D("reports", "04-ontology.md"), "w").write("\n".join(L))
print("reports written:", sorted(os.listdir(D("reports"))))
