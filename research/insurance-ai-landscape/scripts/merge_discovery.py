#!/usr/bin/env python3
"""Merge raw discovery sweeps into one de-duplicated candidate list.
Usage: merge_discovery.py raw/sweep_*.json [raw/gap_*.json] > raw/candidates.json
"""
import json, re, sys
from difflib import SequenceMatcher

STOP = r"\b(inc|llc|ltd|limited|corp|corporation|plc|gmbh|ag|sa|srl|technologies|technology|software|solutions|group|holdings|the|co|company|insurance|insurtech)\b"

def key(name):
    n = name.lower()
    n = re.sub(r"\(.*?\)", " ", n)
    n = re.sub(STOP, " ", n)
    n = re.sub(r"[^a-z0-9]", "", n)
    return n

def domain_of(url):
    if not url: return ""
    u = url.lower().strip()
    u = re.sub(r"^https?://", "", u); u = re.sub(r"^www\.", "", u)
    return u.split("/")[0]

rows, by_key, by_dom = [], {}, {}
for path in sys.argv[1:]:
    data = json.load(open(path))
    comps = data.get("companies", data) if isinstance(data, dict) else data
    for c in comps:
        name = (c.get("name") or "").strip()
        if not name: continue
        k, d = key(name), domain_of(c.get("website"))
        hit = by_key.get(k) or (by_dom.get(d) if d else None)
        if hit is None and len(k) >= 5:
            for kk, r in by_key.items():
                if len(kk) >= 5 and (kk.startswith(k) or k.startswith(kk)) and abs(len(kk) - len(k)) <= 3:
                    hit = r; break
        if hit:
            hit["aliases"].add(name)
            for a in c.get("angles", []) or ([c.get("gap_angle")] if c.get("gap_angle") else []):
                hit["angles"].add(str(a))
            for f in ("website", "hq_country", "status", "parent", "one_liner", "kind", "segment"):
                if not hit.get(f) and c.get(f): hit[f] = c[f]
            continue
        r = dict(c); r["aliases"] = {name}; r["angles"] = set(str(a) for a in (c.get("angles") or []))
        if c.get("gap_angle"): r["angles"].add("gap-%s" % c["gap_angle"])
        rows.append(r); by_key[k] = r
        if d: by_dom[d] = r
for r in rows:
    r["aliases"] = sorted(r["aliases"]); r["angles"] = sorted(r["angles"])
rows.sort(key=lambda r: r["name"].lower())
json.dump({"count": len(rows), "companies": rows}, sys.stdout, indent=1, ensure_ascii=False)
print(f"{len(rows)} unique candidates", file=sys.stderr)
