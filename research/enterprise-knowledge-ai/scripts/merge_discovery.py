#!/usr/bin/env python3
"""Merge and dedupe all discovery agent outputs into one candidate list.

Input:  raw/discovery/*.json   (arrays of {name, website, one_liner, segment, scope, hq_country, evidence_url, notes})
Output: data/candidates.json   (deduped, with provenance)
"""
import json, re, glob, os, sys
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SUFFIXES = r"\b(inc|llc|ltd|limited|gmbh|corp|corporation|co|company|technologies|technology|tech|labs|lab|hq|group|software|platform|the)\b"


def norm_domain(w):
    if not w or not isinstance(w, str):
        return None
    w = w.strip().lower()
    w = re.sub(r"^https?://", "", w)
    w = re.sub(r"^www\.", "", w)
    w = w.split("/")[0].split("?")[0].strip()
    if not w or "." not in w or " " in w:
        return None
    # ignore generic hosting/listing domains that are not company sites
    generic = ("linkedin.com", "crunchbase.com", "ycombinator.com", "github.com", "medium.com",
               "notion.site", "producthunt.com", "apps.apple.com", "play.google.com", "g2.com",
               "appsource.microsoft.com", "chromewebstore.google.com", "substack.com", "wixsite.com")
    if any(w == g or w.endswith("." + g) for g in generic):
        return None
    # fold incumbents' product domains into the parent company
    alias = {"cloud.google.com": "google.com", "workspace.google.com": "google.com", "slack.com": "salesforce.com",
             "aws.amazon.com": "amazon.com", "azure.microsoft.com": "microsoft.com"}
    return alias.get(w, w)


def norm_name(n):
    n = (n or "").lower()
    n = re.sub(r"\(.*?\)", " ", n)          # drop parentheticals
    n = n.replace("&", " and ")
    n = re.sub(r"\.(ai|io|com|co|app|so|dev|tech)\b", " ", n)
    n = re.sub(r"\bai\b", " ", n)
    n = re.sub(SUFFIXES, " ", n)
    n = re.sub(r"[^a-z0-9]+", "", n)
    return n


def load_all():
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, "raw", "discovery", "*.json"))):
        src = os.path.basename(f).replace(".json", "")
        try:
            data = json.load(open(f))
        except Exception as e:
            print(f"!! could not parse {f}: {e}", file=sys.stderr)
            continue
        if isinstance(data, dict):
            data = data.get("companies") or data.get("items") or []
        for r in data:
            if not isinstance(r, dict) or not r.get("name"):
                continue
            r["_src"] = src
            rows.append(r)
    return rows


def main():
    rows = load_all()
    groups = OrderedDict()
    by_domain, by_name = {}, {}
    for r in rows:
        d = norm_domain(r.get("website"))
        n = norm_name(r["name"])
        key = None
        if d and d in by_domain:
            key = by_domain[d]
        elif n and n in by_name:
            key = by_name[n]
        if key is None:
            key = f"K{len(groups)+1:04d}"
            groups[key] = []
        groups[key].append(r)
        if d:
            by_domain.setdefault(d, key)
        if n:
            by_name.setdefault(n, key)

    out = []
    for key, rs in groups.items():
        names = [r["name"].strip() for r in rs]
        name = max(set(names), key=names.count)
        websites = [norm_domain(r.get("website")) for r in rs if norm_domain(r.get("website"))]
        scopes = [r.get("scope") for r in rs if r.get("scope")]
        out.append({
            "key": key,
            "name": name,
            "aliases": sorted(set(names) - {name}),
            "website": max(set(websites), key=websites.count) if websites else None,
            "one_liners": list(OrderedDict.fromkeys(r.get("one_liner") for r in rs if r.get("one_liner")))[:3],
            "segments": list(OrderedDict.fromkeys(r.get("segment") for r in rs if r.get("segment"))),
            "scope_votes": {s: scopes.count(s) for s in set(scopes)},
            "hq_country": next((r.get("hq_country") for r in rs if r.get("hq_country")), None),
            "evidence_urls": list(OrderedDict.fromkeys(r.get("evidence_url") for r in rs if r.get("evidence_url")))[:3],
            "notes": list(OrderedDict.fromkeys(r.get("notes") for r in rs if r.get("notes")))[:3],
            "found_by": sorted(set(r["_src"] for r in rs)),
        })
    out.sort(key=lambda x: x["name"].lower())
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "data", "candidates.json"), "w"), indent=1, ensure_ascii=False)
    print(f"raw records: {len(rows)}  unique candidates: {len(out)}")
    multi = sum(1 for o in out if len(o["found_by"]) > 1)
    print(f"found by 2+ agents: {multi}")
    from collections import Counter
    c = Counter(s for o in out for s in o["found_by"])
    for k, v in sorted(c.items()):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
