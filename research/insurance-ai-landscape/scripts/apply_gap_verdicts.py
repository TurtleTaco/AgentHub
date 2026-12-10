#!/usr/bin/env python3
"""Apply gap-candidate verification verdicts to raw/verified.json in place, keeping existing cids stable.
Usage: apply_gap_verdicts.py <journal.jsonl>"""
import json, sys, os, re
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, 'raw', 'verified.json')
V = json.load(open(path)); recs = V['companies']
norm = lambda s: re.sub(r'[^a-z0-9]', '', (s or '').lower())
byname = {r['name']: r for r in recs}; bynorm = {norm(r['name']): r for r in recs}
labels = {}; verdicts = []
for line in open(sys.argv[1]):
    e = json.loads(line)
    if e['type'] == 'started': labels[e['key']] = e['label']
    if e['type'] == 'result' and labels.get(e['key'], '').startswith('verify:'):
        verdicts += e['result'].get('results', [])
cnt = Counter(); unmatched = 0
for v in verdicts:
    r = byname.get(v['name']) or bynorm.get(norm(v['name']))
    if not r or r.get('verdict') != 'gap_unverified':
        unmatched += 1; continue
    cnt[v['verdict']] += 1
    if v['verdict'] == 'exclude':
        r['verdict'] = 'exclude'; r['reason'] = v.get('reason'); continue
    if v['verdict'] == 'duplicate':
        r['verdict'] = 'duplicate'; r['duplicate_of'] = v.get('duplicate_of'); r['reason'] = v.get('reason')
        tgt = byname.get(v.get('duplicate_of') or '') or bynorm.get(norm(v.get('duplicate_of')))
        if tgt and tgt is not r:
            tgt['aliases'] = sorted(set(tgt.get('aliases') or []) | {r['name']})
            tgt['angles'] = sorted(set(tgt.get('angles') or []) | set(r.get('angles') or []))
        continue
    r.update({k: v.get(k) or r.get(k) for k in ('website', 'hq_country', 'hq_city', 'status', 'parent', 'kind', 'one_liner', 'evidence_url')})
    if v.get('canonical_name') and v['canonical_name'] != r['name']:
        r['aliases'] = sorted(set(r.get('aliases') or []) | {r['name']}); r['name'] = v['canonical_name']
    r['tier'] = v.get('tier', 3); r['verdict'] = 'include' if v['verdict'] == 'include' else 'unsure'; r['reason'] = v.get('reason'); r['source'] = 'gap'
# canonical-name collisions with existing entries -> mark as duplicate
seen = {}
for r in recs:
    if r.get('verdict') not in ('include', 'unsure'): continue
    k = norm(r['name'])
    if k in seen and r.get('source') == 'gap':
        r['verdict'] = 'duplicate'; r['duplicate_of'] = seen[k]['name']; cnt['collision'] += 1
    else: seen.setdefault(k, r)
json.dump(V, open(path, 'w'), indent=1, ensure_ascii=False)
print('gap verdicts', dict(cnt), 'unmatched', unmatched)
print('verified.json now', Counter(r.get('verdict') for r in recs), Counter(r.get('tier') for r in recs if r.get('verdict') in ('include', 'unsure')))
