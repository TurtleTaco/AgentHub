#!/usr/bin/env python3
"""Export slim data files for the artifact page into artifact/data/.

Writes artifact/data/companies.json (short keys, see artifact/index.html) and copies
data/ontology.json, data/stats.json and data/insights.json.
"""
import json, os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, *p)
OUT = D("artifact", "data")
os.makedirs(OUT, exist_ok=True)

comp = json.load(open(D("data", "companies.json")))
cls = json.load(open(D("data", "classification.json")))


def clip(s, n):
    s = (s or "").strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


slim = []
for r in comp:
    c = cls.get(r["id"], {})
    lr = r.get("last_round")
    if isinstance(lr, dict):
        lr = " · ".join(str(x) for x in (lr.get("type") or lr.get("round"), lr.get("amount_usd_m") and f"${lr['amount_usd_m']}M", lr.get("date")) if x)
    emp = r.get("employees")
    if isinstance(emp, dict):
        emp = emp.get("range") or emp.get("value")
    rec = {
        "id": r["id"], "n": r["name"], "c": r.get("hq_country") or "", "city": r.get("hq_city") or "",
        "f": r.get("founded"), "s": r.get("stage_group") or "Unknown", "fs": r.get("funding_stage") or "",
        "t": r.get("total_funding_usd_m"), "lr": clip(str(lr or ""), 120), "v": r.get("valuation_usd_m"),
        "e": clip(str(emp or ""), 40), "eb": r.get("employee_bucket") or "Unknown",
        "o": clip(r.get("one_liner"), 260), "fa": (r.get("focus_areas") or [])[:6],
        "tp": [clip(x, 140) for x in (r.get("target_problems") or [])[:5]],
        "pr": [[clip(p.get("name"), 80), clip(p.get("category"), 40), clip(p.get("description"), 220), p.get("stage") or ""]
               for p in (r.get("products") or [])[:12]],
        "bm": clip(r.get("business_model"), 200), "tr": clip(r.get("traction") if isinstance(r.get("traction"), str) else "; ".join(r.get("traction") or []), 300),
        "ki": (r.get("key_investors") or [])[:8], "w": r.get("website") or "", "st": r.get("status") or "",
        "d": c.get("domains", []), "l": c.get("layers", []), "p": c.get("problems", []), "ua": clip(c.get("unique_angle"), 200),
        "src": [s if isinstance(s, str) else (s.get("url") or "") for s in (r.get("sources") or [])][:5],
    }
    slim.append({k: v for k, v in rec.items() if v not in (None, "", [])} | {"id": r["id"], "n": r["name"]})

json.dump(slim, open(os.path.join(OUT, "companies.json"), "w"), ensure_ascii=False, separators=(",", ":"))
for f in ("ontology.json", "stats.json", "insights.json"):
    if os.path.exists(D("data", f)):
        shutil.copy(D("data", f), os.path.join(OUT, f))
print(len(slim), "companies;", os.path.getsize(os.path.join(OUT, "companies.json")) // 1024, "KB")
