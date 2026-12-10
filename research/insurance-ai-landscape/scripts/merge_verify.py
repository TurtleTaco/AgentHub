#!/usr/bin/env python3
"""Merge verification verdicts (from workflow journals) with raw/candidates.json -> raw/verified.json.
Usage: merge_verify.py <journal.jsonl>... ; reads raw/candidates.json from the research folder."""
import json, sys, os, re
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cands = json.load(open(os.path.join(ROOT, 'raw', 'candidates.json')))['companies']
byname = {c['name']: c for c in cands}
norm = lambda s: re.sub(r'[^a-z0-9]', '', (s or '').lower())
bynorm = {norm(c['name']): c for c in cands}
verdicts = {}
gaps = []
for path in sys.argv[1:]:
    labels = {}
    for line in open(path):
        e = json.loads(line)
        if e['type'] == 'started': labels[e['key']] = e['label']
        if e['type'] != 'result': continue
        lab = labels.get(e['key'], '')
        r = e.get('result') or {}
        if lab.startswith('verify:'):
            for v in r.get('results', []):
                verdicts[v['name']] = dict(v, batch=lab.split(':')[1])
        elif lab.startswith('gap:'):
            for g in r.get('companies', []):
                g['angles'] = [lab.split(':')[1]]; gaps.append(g)
print('verdicts', len(verdicts), 'of', len(cands), 'candidates; gap companies', len(gaps))
cnt = Counter(v['verdict'] for v in verdicts.values()); print(cnt)
print('tiers', Counter(v.get('tier') for v in verdicts.values() if v['verdict'] == 'include'))
# resolve duplicates: merge angles/aliases into the canonical target
out = {}
dups = 0; unmatched = 0
def canon_key(v): return norm(v.get('canonical_name') or v['name'])
for name, v in verdicts.items():
    c = byname.get(name) or bynorm.get(norm(name))
    if not c: unmatched += 1; c = {'name': name, 'angles': [], 'aliases': []}
    if v['verdict'] == 'exclude': continue
    if v['verdict'] == 'duplicate':
        dups += 1
        tgt = v.get('duplicate_of') or v.get('canonical_name')
        tv = verdicts.get(tgt)
        key = canon_key(tv) if tv else norm(tgt)
        rec = out.setdefault(key, {'name': tgt, 'angles': [], 'aliases': [], 'pending': True})
        rec['angles'] = sorted(set(rec['angles']) | set(c.get('angles', [])))
        rec['aliases'] = sorted(set(rec['aliases']) | set(c.get('aliases', [])) | {name})
        continue
    key = canon_key(v)
    rec = out.get(key)
    if rec and not rec.get('pending'):
        # two includes resolving to same canonical name -> merge
        rec['angles'] = sorted(set(rec['angles']) | set(c.get('angles', [])))
        rec['aliases'] = sorted(set(rec['aliases']) | set(c.get('aliases', [])) | {name})
        rec['tier'] = min(rec['tier'], v.get('tier', 3))
        continue
    new = {
        'name': v.get('canonical_name') or name, 'website': v.get('website') or c.get('website'), 'one_liner': v.get('one_liner') or c.get('one_liner'),
        'kind': v.get('kind') or c.get('kind'), 'hq_country': v.get('hq_country') or c.get('hq_country'), 'hq_city': v.get('hq_city'),
        'status': v.get('status') or c.get('status'), 'parent': v.get('parent') or c.get('parent'), 'tier': v.get('tier', 3),
        'verdict': v['verdict'], 'reason': v.get('reason'), 'evidence_url': v.get('evidence_url') or c.get('evidence_url'),
        'segment': c.get('segment'), 'source': c.get('source'),
        'angles': sorted(set((rec or {}).get('angles', [])) | set(c.get('angles', []))),
        'aliases': sorted(set((rec or {}).get('aliases', [])) | set(c.get('aliases', [])) | ({name} if name != (v.get('canonical_name') or name) else set())),
    }
    out[key] = new
pending = [k for k, r in out.items() if r.get('pending')]
print('duplicates folded', dups, 'unmatched names', unmatched, 'dangling duplicate targets', len(pending))
for k in pending:
    r = out[k]; c = byname.get(r['name']) or bynorm.get(k)
    if c:
        r.update({kk: c.get(kk) for kk in ('website', 'one_liner', 'kind', 'hq_country', 'status', 'parent', 'segment', 'source', 'evidence_url')}); r['tier'] = 3; r['verdict'] = 'include'; r.pop('pending')
    else:
        del out[k]
# gap companies: add those not already present
added = 0
for g in gaps:
    k = norm(g['name'])
    if k in out or k in bynorm: continue
    out[k] = dict(g, tier=None, verdict='gap_unverified', aliases=[], source=g.get('source'))
    added += 1
print('gap companies added (unverified)', added)
recs = sorted(out.values(), key=lambda r: ((r.get('tier') or 9), r['name'].lower()))
for i, r in enumerate(recs): r['cid'] = f'c{i+1:04d}'
json.dump({'count': len(recs), 'companies': recs}, open(os.path.join(ROOT, 'raw', 'verified.json'), 'w'), indent=1, ensure_ascii=False)
json.dump(verdicts, open(os.path.join(ROOT, 'raw', 'verification_verdicts.json'), 'w'), indent=0, ensure_ascii=False)
print('verified.json companies', len(recs), Counter(r['verdict'] for r in recs), Counter(r.get('tier') for r in recs))
