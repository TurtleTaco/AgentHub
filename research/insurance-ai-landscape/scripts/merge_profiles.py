#!/usr/bin/env python3
"""Merge per-batch profile files into profiles/companies.json.
Usage: merge_profiles.py <profile_dir>
Copies each profile_*.json into profiles/batches/, joins with raw/verified.json (tier, aliases, angles),
validates ontology ids, and reports coverage."""
import json, sys, os, glob, re
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sys.argv[1]
os.makedirs(os.path.join(ROOT, 'profiles', 'batches'), exist_ok=True)
ver = {c['cid']: c for c in json.load(open(os.path.join(ROOT, 'raw', 'verified.json')))['companies']}
ont = json.load(open(os.path.join(ROOT, 'ontology', 'ontology.json')))
cats = {c['id'] for d in ont['domains'] for c in d['categories']}
fac = {f['id']: {v['id'] for v in f['values']} for f in ont['facets']}
profiles = {}
bad_cat = Counter(); files = 0
for path in sorted(glob.glob(os.path.join(src, 'profile_*.json'))):
    files += 1
    d = json.load(open(path))
    json.dump(d, open(os.path.join(ROOT, 'profiles', 'batches', os.path.basename(path)), 'w'), ensure_ascii=False, indent=1)
    for p in (d['profiles'] if isinstance(d, dict) else d):
        v = ver.get(p.get('cid'))
        if not v:
            continue
        p['tier'] = v.get('tier')
        p['aliases'] = sorted(set(v.get('aliases') or []) - {p.get('name')})
        p['angles'] = v.get('angles') or []
        p['discovery_source'] = v.get('source')
        pc = p.get('primary_category')
        if pc not in cats:
            bad_cat[pc] += 1
        p['categories'] = [c for c in dict.fromkeys([pc] + (p.get('categories') or [])) if c in cats][:4]
        p['buyers'] = [b for b in (p.get('buyers') or []) if b in fac.get('buyer', set())]
        p['lines'] = [l for l in (p.get('lines') or []) if l in fac.get('line_of_business', set())]
        if pc not in cats and p['categories']:
            p['primary_category'] = p['categories'][0]
        profiles[p['cid']] = p
out = sorted(profiles.values(), key=lambda p: p['cid'])
json.dump(out, open(os.path.join(ROOT, 'profiles', 'companies.json'), 'w'), ensure_ascii=False, indent=1)
print(f'{files} batch files, {len(out)} profiles merged')
print('status', Counter(p.get('status') for p in out).most_common())
print('kind', Counter(p.get('kind') for p in out).most_common())
print('confidence', Counter(p.get('confidence') for p in out).most_common())
print('invalid primary categories', sum(bad_cat.values()), bad_cat.most_common(8))
print('no category after cleanup', sum(1 for p in out if not p['categories']))
print('with funding', sum(1 for p in out if p.get('total_raised_usd_m')), 'with founded', sum(1 for p in out if p.get('founded')), 'avg products', round(sum(len(p.get('products') or []) for p in out) / max(1, len(out)), 1))
missing = [c for c, v in ver.items() if c not in profiles and v.get('verdict') in ('include', 'unsure')]
print('verified companies still without a profile', len(missing))

# ---- apply fact-check corrections if a check directory is given as argv[2]
if len(sys.argv) > 2:
    chk_dir = sys.argv[2]
    byc = {p['cid']: p for p in out}
    applied = Counter(); verdicts = Counter(); dropped = []
    for path in sorted(glob.glob(os.path.join(chk_dir, 'check_*.json'))):
        d = json.load(open(path))
        json.dump(d, open(os.path.join(ROOT, 'profiles', 'batches', os.path.basename(path)), 'w'), ensure_ascii=False, indent=1)
        for c in d.get('checks', []):
            p = byc.get(c.get('cid'))
            if not p: continue
            verdicts[c['verdict']] += 1
            if c['verdict'] in ('out_of_scope', 'duplicate'):
                p['status'] = 'out_of_scope' if c['verdict'] == 'out_of_scope' else p.get('status')
                if c['verdict'] == 'duplicate': p['duplicate_of'] = c.get('duplicate_of_cid'); dropped.append(p['cid'])
            for fx in c.get('corrections', []):
                f, v = fx['field'], fx['new_value']
                if f in ('categories', 'buyers', 'lines') and isinstance(v, str): v = [x.strip() for x in v.split(',') if x.strip()]
                p[f] = v; applied[f] += 1
                p.setdefault('fact_check', []).append({'field': f, 'reason': fx.get('reason'), 'source': fx.get('source')})
                if fx.get('source') and fx['source'] not in (p.get('sources') or []): p.setdefault('sources', []).append(fx['source'])
            names = {x['name'].lower() for x in p.get('products') or []}
            for ap in c.get('added_products') or []:
                if ap['name'].lower() not in names: p.setdefault('products', []).append(ap)
            for an in c.get('added_news') or []: p.setdefault('news', []).append(an)
            p['fact_checked'] = True
    for p in out:
        pc = p.get('primary_category')
        p['categories'] = [c for c in dict.fromkeys([pc] + (p.get('categories') or [])) if c in cats][:4]
        if pc not in cats and p['categories']: p['primary_category'] = p['categories'][0]
        p['buyers'] = [b for b in (p.get('buyers') or []) if b in fac.get('buyer', set())]
        p['lines'] = [l for l in (p.get('lines') or []) if l in fac.get('line_of_business', set())]
    out = [p for p in out if p['cid'] not in set(dropped)]
    json.dump(out, open(os.path.join(ROOT, 'profiles', 'companies.json'), 'w'), ensure_ascii=False, indent=1)
    print('fact-check verdicts', dict(verdicts), 'fields corrected', applied.most_common(12), 'duplicates dropped', len(dropped))
