#!/usr/bin/env python3
"""Assemble profiles + ontology into the dataset and the published site.

Inputs : raw/profiles/*.json, ontology/ontology.json (falls back to ontology_v1_draft.json),
         data/takeaways.json (optional), data/method.json (optional)
Outputs: data/companies.json, data/companies.csv, data/excluded_profiling.json,
         ontology/mindmap.json, site/index.html, site/companies.json
"""
import json, glob, os, csv, itertools, collections, datetime, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: os.path.join(ROOT, *p)

onto_path = J("ontology", "ontology.json") if os.path.exists(J("ontology", "ontology.json")) else J("ontology", "ontology_v1_draft.json")
ONTO = json.load(open(onto_path))

COLORS = {"FLOW": "#e08a2e", "PEOPLE": "#d05fa8", "CONV": "#c2a01e", "KB": "#8a5cf0", "DATA": "#17a398",
          "MEM": "#7c8ea3", "SEARCH": "#3d7be0", "OUT": "#d64545", "APPLY": "#2fbf8f", "VERT": "#a0703f"}
STAGE_ORDER = {"Capture": 0, "Structure": 1, "Put to work": 2}
REGION = {
    "North America": ["United States", "Canada", "USA", "US"],
    "Europe": ["United Kingdom", "UK", "Germany", "France", "Netherlands", "Sweden", "Switzerland", "Spain", "Italy", "Ireland",
               "Denmark", "Norway", "Finland", "Belgium", "Austria", "Poland", "Portugal", "Estonia", "Czech Republic", "Czechia",
               "Lithuania", "Latvia", "Romania", "Greece", "Hungary", "Luxembourg", "Ukraine", "Bulgaria", "Croatia", "Serbia", "Slovenia", "Iceland", "Cyprus", "Malta"],
    "Asia-Pacific": ["India", "Singapore", "Japan", "South Korea", "Korea", "China", "Australia", "New Zealand", "Hong Kong", "Taiwan",
                     "Indonesia", "Vietnam", "Philippines", "Malaysia", "Thailand", "Pakistan", "Bangladesh", "Sri Lanka"],
    "Middle East & Africa": ["Israel", "United Arab Emirates", "UAE", "Saudi Arabia", "Qatar", "Egypt", "Nigeria", "Kenya", "South Africa",
                             "Turkey", "Jordan", "Lebanon", "Morocco", "Ghana", "Bahrain", "Kuwait", "Oman"],
    "Latin America": ["Brazil", "Mexico", "Argentina", "Chile", "Colombia", "Peru", "Uruguay", "Costa Rica", "Ecuador"],
}
C2R = {c: r for r, cs in REGION.items() for c in cs}
COUNTRY_FIX = {"USA": "United States", "US": "United States", "UK": "United Kingdom", "UAE": "United Arab Emirates", "Korea": "South Korea", "Czechia": "Czech Republic"}
STAGES = ["Bootstrapped", "Pre-seed/Seed", "Series A", "Series B", "Series C", "Series D+", "Growth/PE", "Public", "Subsidiary/Acquired", "Unknown"]
EMPS = ["1-10", "11-50", "51-200", "201-500", "501-1000", "1001-5000", "5001+", "Unknown"]


def load_profiles():
    rows = []
    for f in sorted(glob.glob(J("raw", "profiles", "*.json"))):
        try:
            d = json.load(open(f))
        except Exception as e:
            print("!! bad json", f, e)
            continue
        rows += [r for r in d if isinstance(r, dict) and r.get("name")]
    return rows


def main():
    domains = sorted(ONTO["domains"], key=lambda d: STAGE_ORDER.get(d.get("stage"), 9))
    cat2dom = {c["id"]: d["id"] for d in domains for c in d["categories"]}
    profiles = load_profiles()
    ov_path = J("data", "overrides.json")
    overrides = json.load(open(ov_path)) if os.path.exists(ov_path) else {}
    for p in profiles:
        o = overrides.get(p.get("cid"))
        if not o:
            continue
        add = o.get("add_categories", [])
        p["categories"] = list(dict.fromkeys((p.get("categories") or []) + add))
        for k, v in o.items():
            if k != "add_categories":
                p[k] = v
    kept, excluded, seen = [], [], set()
    for p in profiles:
        key = (p.get("name") or "").strip().lower()
        if p.get("scope") == "out" or key in seen:
            excluded.append({"cid": p.get("cid"), "name": p.get("name"), "reason": p.get("notes") or ("duplicate" if key in seen else "out")})
            continue
        seen.add(key)
        cats = [c for c in (p.get("categories") or []) if c in cat2dom]
        prim = p.get("primary") if p.get("primary") in cat2dom else (cats[0] if cats else None)
        if not prim:
            excluded.append({"cid": p.get("cid"), "name": p.get("name"), "reason": "no valid category"})
            continue
        if prim not in cats:
            cats = [prim] + cats
        p["categories"] = list(dict.fromkeys(cats))
        p["primary"] = prim
        p["primary_domain"] = cat2dom[prim]
        p["domains"] = list(dict.fromkeys(cat2dom[c] for c in p["categories"]))
        country = COUNTRY_FIX.get(p.get("hq_country"), p.get("hq_country"))
        p["hq_country"] = country
        p["region"] = C2R.get(country, "Other/Unknown")
        if p.get("stage") not in STAGES:
            p["stage"] = "Unknown"
        if p.get("employees_bin") not in EMPS:
            p["employees_bin"] = "Unknown"
        if p.get("status") == "acquired":
            p["stage"] = "Subsidiary/Acquired"
        kept.append(p)

    # Verra similarity
    verra = next((c for c in kept if c["name"].lower().startswith("verra")), None)
    vset = set(verra["categories"]) if verra else set()
    for c in kept:
        c["verra_sim"] = round(len(vset & set(c["categories"])) / len(vset), 3) if vset and c is not verra else (1.0 if c is verra else 0)

    # category & domain stats
    cat_all = collections.Counter(cat for c in kept for cat in c["categories"])
    cat_prim = collections.Counter(c["primary"] for c in kept)
    dom_all = collections.Counter(d for c in kept for d in c["domains"])
    dom_prim = collections.Counter(c["primary_domain"] for c in kept)
    out_domains = []
    for d in domains:
        out_domains.append({"id": d["id"], "name": d["name"], "def": d.get("def"), "stage": d.get("stage"), "color": COLORS.get(d["id"], "#888"),
                            "count": dom_all[d["id"]], "primary_count": dom_prim[d["id"]],
                            "categories": [{"id": c["id"], "name": c["name"], "def": c["def"], "count": cat_all[c["id"]], "primary_count": cat_prim[c["id"]]} for c in d["categories"]]})
    ids = [d["id"] for d in domains]
    matrix = {a: {b: sum(1 for c in kept if a in c["domains"] and b in c["domains"]) for b in ids} for a in ids}
    pairs = collections.Counter()
    for c in kept:
        for a, b in itertools.combinations(sorted(set(c["categories"])), 2):
            pairs[(a, b)] += 1
    catrows = []
    for d in domains:
        for cat in d["categories"]:
            prim = [c for c in kept if c["primary"] == cat["id"]]
            catrows.append({"id": cat["id"], "name": cat["name"], "domain": d["id"], "players": cat_all[cat["id"]], "primary_players": len(prim),
                            "specialists": sum(1 for c in kept if c["categories"] == [cat["id"]]),
                            "primary_raised_usd_m": round(sum(c.get("total_raised_usd_m") or 0 for c in prim), 1)})

    def ctr(vals, order=None):
        cc = collections.Counter(vals)
        if order:
            return [[k, cc.get(k, 0)] for k in order]
        return [[k, v] for k, v in cc.most_common()]

    stage_of = {d["id"]: d.get("stage") for d in domains}
    stats = {
        "by_region": ctr([c["region"] for c in kept], ["North America", "Europe", "Asia-Pacific", "Middle East & Africa", "Latin America", "Other/Unknown"]),
        "by_country": ctr([c["hq_country"] or "Unknown" for c in kept]),
        "by_stage": ctr([c["stage"] for c in kept], STAGES),
        "by_employees": ctr([c["employees_bin"] for c in kept], EMPS),
        "by_founded": sorted([[y, n] for y, n in collections.Counter(c["founded"] for c in kept if isinstance(c.get("founded"), int)).items()]),
        "by_source": ctr([s for c in kept for s in (c.get("captures") or [])], ONTO["sources"]),
        "by_lifecycle": ctr([stage_of[c["primary_domain"]] for c in kept], ["Capture", "Structure", "Put to work"]),
        "by_model": ctr([c.get("model") or "point" for c in kept]),
    }
    acq = collections.defaultdict(list)
    for c in kept:
        if c.get("status") == "acquired" and c.get("parent"):
            yr = next((n[:4] for n in (c.get("news") or []) if "acqui" in n.lower()), None)
            acq[c["parent"]].append({"name": c["name"], "cid": c["cid"], "year": yr})
    acquirers = sorted([{"name": k, "items": v} for k, v in acq.items() if len(v) >= 2], key=lambda a: -len(a["items"]))

    # Verra funnel (cumulative)
    def has(c, cats=(), cust=(), surf=(), dep=()):
        return (not cats or set(cats) & set(c["categories"])) and (not cust or set(cust) & set(c.get("customers") or [])) \
            and (not surf or set(surf) & set(c.get("surfaces") or [])) and (not dep or set(dep) & set(c.get("deployment") or []))
    step1 = [c for c in kept if has(c, cats=[x["id"] for d in domains if d["id"] in ("SEARCH",) for x in d["categories"]] + ["VERT.ps", "VERT.finance", "KB.wiki", "MEM.rag"])]
    step2 = [c for c in step1 if has(c, cats=["APPLY.draft"])]
    step3 = [c for c in step2 if has(c, cats=["VERT.ps"], cust=["Consulting & professional services"]) or "VERT.ps" in c["categories"]]
    step4 = [c for c in step3 if has(c, surf=["Microsoft Office add-in"])]
    step5 = [c for c in step4 if has(c, dep=["Single-tenant / private cloud", "On-premise"])]
    funnel = [{"label": "Answers from company knowledge", "cids": [c["cid"] for c in step1]},
              {"label": "+ drafts deliverables from past work", "cids": [c["cid"] for c in step2]},
              {"label": "+ built for professional-services firms", "cids": [c["cid"] for c in step3]},
              {"label": "+ works inside Word / Excel / PowerPoint", "cids": [c["cid"] for c in step4]},
              {"label": "+ single-tenant or on-prem", "cids": [c["cid"] for c in step5]}]

    takeaways = json.load(open(J("data", "takeaways.json"))) if os.path.exists(J("data", "takeaways.json")) else []
    method = json.load(open(J("data", "method.json"))) if os.path.exists(J("data", "method.json")) else {"steps": [], "facets": [], "caveats": [], "files": []}
    summary = {
        "asOf": datetime.date.today().isoformat(), "domains": out_domains, "domain_ids": ids, "domain_matrix": matrix,
        "pairs": [{"a": a, "b": b, "count": n} for (a, b), n in pairs.most_common(40)], "catRows": catrows, "stats": stats,
        "acquirers": acquirers, "models": ONTO["models"], "customers": ONTO["customers"], "surfaces": ONTO["surfaces"], "sources": ONTO["sources"],
        "takeaways": takeaways, "method": method, "verra": {"cid": verra["cid"] if verra else None, "funnel": funnel},
    }

    kept.sort(key=lambda c: c["name"].lower())
    os.makedirs(J("data"), exist_ok=True)
    json.dump(kept, open(J("data", "companies.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(excluded, open(J("data", "excluded_profiling.json"), "w"), indent=1, ensure_ascii=False)
    json.dump({k: summary[k] for k in ("domains", "domain_ids", "domain_matrix", "pairs", "catRows", "stats", "verra")}, open(J("ontology", "mindmap.json"), "w"), indent=1, ensure_ascii=False)
    cols = ["cid", "name", "website", "scope", "status", "parent", "hq_city", "hq_country", "region", "founded", "employees_bin", "stage",
            "total_raised_usd_m", "valuation_usd_m", "primary", "primary_domain", "categories", "model", "captures", "customers", "verra", "verra_sim", "focus", "unique_angle", "confidence"]
    with open(J("data", "companies.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for c in kept:
            w.writerow(["; ".join(c.get(k) or []) if isinstance(c.get(k), list) else c.get(k) for k in cols])

    # site
    os.makedirs(J("site"), exist_ok=True)
    tpl = open(J("scripts", "template.html")).read()
    # the published page is market-wide: no reference-company lens
    site_summary = {k: v for k, v in summary.items() if k != "verra"}
    html = tpl.replace("/*__SUMMARY__*/null", json.dumps(site_summary, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
    open(J("site", "index.html"), "w").write(html)

    def site_row(c):
        r = {k: v for k, v in c.items() if k not in ("verra", "verra_reason", "verra_sim")}
        if r.get("notes") and c["name"].lower() != "verra":
            r["notes"] = " ".join(x for x in re.split(r"(?<=[.;])\s+", r["notes"]) if not re.search(r"verra", x, re.I)) or None
        return r
    with open(J("site", "companies.json"), "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(site_row(c), ensure_ascii=False, separators=(",", ":")) for c in kept) + "\n]\n")
    print(f"profiles {len(profiles)} kept {len(kept)} excluded {len(excluded)}")
    print("by domain (primary):", dict(dom_prim))
    print("verra:", verra["name"] if verra else None, "funnel:", [len(s["cids"]) for s in funnel])


if __name__ == "__main__":
    main()
