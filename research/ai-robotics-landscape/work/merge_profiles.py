#!/usr/bin/env python3
"""Merge profile + verify workflow journals into the final company dataset.

Usage: merge_profiles.py JOURNAL.jsonl [...]
Reads batch inputs from work/batches/*.json (for discovery segments), applies the
fact-checker's corrections to each profile, de-duplicates across batches and writes
data/companies.json, data/companies.csv and data/excluded.json.
"""
import csv, glob, json, os, re, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "work"))
from merge_discovery import norm_name, domain  # noqa: E402

COUNTRY = {
    "usa": "United States", "us": "United States", "u.s.": "United States", "united states": "United States",
    "united states of america": "United States", "america": "United States",
    "uk": "United Kingdom", "u.k.": "United Kingdom", "england": "United Kingdom", "scotland": "United Kingdom",
    "great britain": "United Kingdom", "britain": "United Kingdom",
    "prc": "China", "mainland china": "China", "people's republic of china": "China", "china (mainland)": "China",
    "hong kong sar": "Hong Kong", "hong kong, china": "Hong Kong",
    "korea": "South Korea", "republic of korea": "South Korea", "s. korea": "South Korea",
    "uae": "United Arab Emirates", "the netherlands": "Netherlands", "holland": "Netherlands",
    "czech republic": "Czechia", "türkiye": "Turkey", "taiwan, china": "Taiwan", "ksa": "Saudi Arabia",
}


def norm_country(c):
    if not c:
        return "Unknown"
    c = c.strip()
    first = re.split(r"[/;,(]| and ", c)[0].strip()
    k = first.lower().rstrip(".")
    if k in COUNTRY:
        return COUNTRY[k]
    if not first or "not stated" in k or k in ("unknown", "n/a", "-"):
        return "Unknown"
    return first[:1].upper() + first[1:]


def stage_group(stage, ctype, status):
    s = (stage or "").lower()
    if status in ("acquired", "merged") or s.startswith("acquired") or "acquired by" in s:
        return "Acquired"
    if "public" in s or "ipo" in s or "listed" in s or ctype == "public_company":
        return "Public"
    if "division" in s or "subsidiary" in s or "corporate" in s or ctype in ("big_tech_division", "subsidiary"):
        return "Corporate / division"
    if "pre-a" in s:
        return "Seed"
    if "pre-seed" in s or "preseed" in s or "pre seed" in s or "angel" in s or re.search(r"\bseed\b", s):
        return "Seed"
    m = re.search(r"series\s*([a-z])", s)
    if m:
        L = m.group(1).upper()
        if L == "A" or "pre-a" in s or "pre-series a" in s:
            return "Series A"
        if L == "B":
            return "Series B"
        if L == "C":
            return "Series C"
        return "Series D+"
    if "pre-ipo" in s or "late" in s or "growth" in s or "strategic" in s:
        return "Late-stage private"
    if "bootstrap" in s or "self-funded" in s:
        return "Bootstrapped"
    if "grant" in s or "state" in s or "government" in s or "university" in s or ctype == "research_institute":
        return "Grant / state / research"
    if s.startswith("private") or "family-owned" in s or "pe-backed" in s or "non-profit" in s:
        return "Private (undisclosed)"
    return "Unknown"


def emp_bucket(n):
    if n is None:
        return "Unknown"
    for lim, lab in ((10, "1-10"), (50, "11-50"), (200, "51-200"), (500, "201-500"), (1000, "501-1,000"),
                     (5000, "1,001-5,000"), (10**9, "5,000+")):
        if n <= lim:
            return lab
    return "Unknown"


def to_num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).replace(",", "").strip()
    m = re.search(r"-?\d+(\.\d+)?", s)
    if not m:
        return None
    x = float(m.group(0))
    if re.search(r"\bb(illion)?\b|bn", s.lower()) and x < 1000:
        x *= 1000
    return x


def slug(s):
    s = re.sub(r"\(.*?\)", "", s).lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "c"


def load_batches():
    seg = {}
    for f in glob.glob(os.path.join(ROOT, "work", "batches", "b*.json")) + glob.glob(os.path.join(ROOT, "work", "batches", "g*.json")) + glob.glob(os.path.join(ROOT, "work", "batches", "h*.json")):
        bid = os.path.basename(f)[:-5]
        for r in json.load(open(f)):
            seg[(bid, r["name"])] = r
    return seg


def read_journals(paths):
    prof, ver = {}, {}
    for p in paths:
        labels = {}
        for line in open(p):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("type") == "started":
                labels[r["key"]] = r.get("label", "")
            elif r.get("type") == "result" and isinstance(r.get("result"), dict):
                lab = labels.get(r["key"], "")
                kind, _, bid = lab.partition(":")
                if kind == "profile" and "profiles" in r["result"]:
                    if r["result"]["profiles"] or bid not in prof:
                        prof[bid] = r["result"]["profiles"]
                elif kind == "verify" and "checks" in r["result"]:
                    ver[bid] = r["result"]["checks"]
    return prof, ver


NUM_FIELDS = {"total_funding_usd_m", "valuation_usd_m", "employees_estimate", "founded"}


def apply_checks(p, chk):
    p["verification"] = {"verdict": chk.get("verdict", "unverifiable"), "note": chk.get("note", ""), "corrections": []}
    v = chk.get("verdict")
    if v == "remove":
        p["status"] = "removed"
    if v == "restore" and p.get("status") in ("not_found", "out_of_scope"):
        p["status"] = "active"
    for c in chk.get("corrections") or []:
        f, val = c.get("field"), c.get("value", "")
        if not f:
            continue
        p["verification"]["corrections"].append({"field": f, "value": val, "source": c.get("source", "")})
        if f == "products_add":
            parts = re.split(r"\s+[-–—:]\s+", val, 1)
            p.setdefault("products", []).append({"name": parts[0].strip(), "description": parts[1].strip() if len(parts) > 1 else "",
                                                 "category": "", "stage": "", "added_by_verifier": True})
        elif f == "key_investors":
            inv = [x.strip() for x in re.split(r",|;", val) if x.strip()]
            p["key_investors"] = list(dict.fromkeys((p.get("key_investors") or []) + inv))[:8]
        elif f in NUM_FIELDS:
            x = to_num(val)
            if x is not None:
                p[f] = int(x) if f in ("founded", "employees_estimate") else round(x, 1)
        else:
            p[f] = val
        if c.get("source"):
            p.setdefault("sources", []).append(c["source"])


def main():
    paths = sys.argv[1:]
    seg = load_batches()
    prof, ver = read_journals(paths)
    out, excluded = [], []
    missing_verify = 0
    for bid, plist in sorted(prof.items()):
        checks = {(c.get("name") or "").strip().lower(): c for c in ver.get(bid, [])}
        if bid not in ver:
            missing_verify += 1
        for p in plist:
            p = dict(p)
            p["batch"] = bid
            src = seg.get((bid, p.get("input_name", ""))) or {}
            p["discovery_segments"] = src.get("segments", [])
            p["aliases"] = src.get("aliases", [])
            chk = checks.get((p.get("name") or "").strip().lower()) or checks.get((p.get("input_name") or "").strip().lower())
            if chk:
                apply_checks(p, chk)
            else:
                p["verification"] = {"verdict": "not_checked", "note": "", "corrections": []}
            if p.get("status") in ("not_found", "out_of_scope", "duplicate", "removed"):
                excluded.append({k: p.get(k) for k in ("name", "input_name", "status", "status_note", "batch", "verification")})
                continue
            out.append(p)
    # batches that never got a profile (e.g. stopped by safeguards): keep discovery-level records
    for f in sorted(glob.glob(os.path.join(ROOT, "work", "batches", "[bg][0-9]*.json"))):
        bid = os.path.basename(f)[:-5]
        if bid in prof:
            continue
        for r in json.load(open(f)):
            out.append({"input_name": r["name"], "name": r["name"], "status": "not_profiled",
                        "status_note": "profile agent for this batch was stopped by an automated safety filter; discovery-level data only",
                        "website": r.get("website", ""), "hq_city": r.get("hq_city", ""), "hq_country": r.get("hq_country", ""),
                        "founded": int(r["founded"]) if str(r.get("founded", "")).isdigit() else None,
                        "one_liner": (r.get("focus") or [""])[0], "focus_areas": [], "target_problems": [], "products": [],
                        "funding_stage": "Unknown", "last_round": "; ".join(r.get("funding_hints") or [])[:300],
                        "employees": "; ".join(r.get("employees_hints") or []) or "Unknown", "confidence": "low",
                        "sources": r.get("sources") or [], "batch": bid, "discovery_segments": r.get("segments", []),
                        "aliases": r.get("aliases", []), "verification": {"verdict": "not_checked", "note": "", "corrections": []}})
    # cross-batch dedup
    merged, keyix, domix = [], {}, {}
    def score(r):
        return (len(r.get("products") or []), {"high": 3, "medium": 2, "low": 1}.get(r.get("confidence"), 0))
    for p in out:
        k = norm_name(p.get("name", ""))
        d = domain(p.get("website", ""))
        hit = keyix.get(k) if k in keyix else (domix.get(d) if d else None)
        if hit is None:
            keyix[k] = len(merged)
            if d:
                domix.setdefault(d, len(merged))
            merged.append(p)
        else:
            a = merged[hit]
            keep, drop = (a, p) if score(a) >= score(p) else (p, a)
            keep["discovery_segments"] = list(dict.fromkeys(keep.get("discovery_segments", []) + drop.get("discovery_segments", [])))
            keep["aliases"] = list(dict.fromkeys(keep.get("aliases", []) + [drop.get("name", "")] + drop.get("aliases", [])))
            names = {(x.get("name") or "").lower() for x in keep.get("products") or []}
            for pr in drop.get("products") or []:
                if (pr.get("name") or "").lower() not in names:
                    keep.setdefault("products", []).append(pr)
            for f in ("total_funding_usd_m", "valuation_usd_m", "employees_estimate", "founded", "hq_city", "website", "last_round"):
                if keep.get(f) in (None, "", "Unknown") and drop.get(f) not in (None, "", "Unknown"):
                    keep[f] = drop[f]
            merged[hit] = keep
            excluded.append({"name": drop.get("name"), "status": "duplicate_cross_batch", "status_note": f"merged into {keep.get('name')}", "batch": drop.get("batch")})
    # normalise + ids
    seen = set()
    for p in merged:
        p["hq_country"] = norm_country(p.get("hq_country"))
        p["stage_group"] = stage_group(p.get("funding_stage"), p.get("company_type"), p.get("status"))
        e = p.get("employees_estimate")
        if e is None:
            e = to_num(p.get("employees"))
            if e is not None and re.search(r"\d+\s*[-–]\s*\d+", str(p.get("employees"))):
                lo, hi = [float(x) for x in re.findall(r"\d+", str(p.get("employees")).replace(",", ""))[:2]]
                e = (lo + hi) / 2
            if e is not None:
                p["employees_estimate"] = int(e)
        p["employee_bucket"] = emp_bucket(p.get("employees_estimate"))
        p["sources"] = list(dict.fromkeys(p.get("sources") or []))[:12]
        i = slug(p.get("name", ""))
        while i in seen:
            i += "-2"
        seen.add(i)
        p["id"] = i
    merged.sort(key=lambda r: r.get("name", "").lower())
    json.dump(merged, open(os.path.join(ROOT, "data", "companies.json"), "w"), ensure_ascii=False, indent=1)
    json.dump(excluded, open(os.path.join(ROOT, "data", "excluded.json"), "w"), ensure_ascii=False, indent=1)
    cols = ["id", "name", "status", "hq_city", "hq_country", "founded", "one_liner", "company_type", "funding_stage", "stage_group",
            "total_funding_usd_m", "last_round", "valuation_usd_m", "employees", "employees_estimate", "employee_bucket",
            "website", "business_model", "focus_areas", "target_problems", "industries_served", "products", "key_investors",
            "traction", "confidence", "verification", "discovery_segments"]
    with open(os.path.join(ROOT, "data", "companies.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for p in merged:
            row = []
            for c in cols:
                v = p.get(c)
                if c == "products":
                    v = " | ".join(f"{x.get('name')}: {x.get('description', '')}" for x in v or [])
                elif c == "verification":
                    v = (v or {}).get("verdict", "")
                elif isinstance(v, list):
                    v = "; ".join(str(x) for x in v)
                row.append("" if v is None else v)
            w.writerow(row)
    stats = defaultdict(int)
    for p in merged:
        stats[p["verification"]["verdict"]] += 1
    print(json.dumps({"profile_batches": len(prof), "verify_batches": len(ver), "batches_missing_verify": missing_verify,
                      "kept": len(merged), "excluded": len(excluded), "verdicts": stats}, indent=1))


if __name__ == "__main__":
    main()
