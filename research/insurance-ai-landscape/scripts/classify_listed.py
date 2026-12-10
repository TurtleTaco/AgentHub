#!/usr/bin/env python3
"""Give verified-but-unprofiled companies a primary category with a TF-IDF nearest-neighbour vote
trained on profiled companies (their verification one-liner + segment -> fact-checked primary_category)
plus the ontology's own category text. Writes profiles/listed.json and prints leave-one-out accuracy."""
import json, math, re, os
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)
ver = json.load(open(P('raw', 'verified.json')))['companies']
prof = {c['cid']: c for c in json.load(open(P('profiles', 'companies.json')))}
import glob
ever = {x.get('cid') for f in glob.glob(P('profiles', 'batches', 'profile_*.json')) for x in (lambda d: d['profiles'] if isinstance(d, dict) else d)(json.load(open(f)))}
ont = json.load(open(P('ontology', 'ontology.json')))
STOP = set('a an the and or of for to in on with by from at as is are its their insurance insurer insurers insurtech platform software solutions solution provider company services service based ai data tools tool using use that which into across'.split())
tok = lambda s: [w for w in re.findall(r'[a-z][a-z0-9&]+', (s or '').lower()) if w not in STOP and len(w) > 2]
text = lambda v: ' '.join(str(v.get(k) or '') for k in ('one_liner', 'segment', 'reason'))
train = []  # (tokens, label)
for v in ver:
    p = prof.get(v['cid'])
    if p and p.get('primary_category') and p.get('status') != 'out_of_scope':
        train.append((tok(text(v)), p['primary_category']))
cat_docs = []
for d in ont['domains']:
    for c in d['categories']:
        cat_docs.append((tok(' '.join([c['name'], c.get('def', ''), ' '.join(c.get('includes') or []), ' '.join(c.get('examples') or [])])), c['id']))
docs = train + cat_docs
df = Counter(w for t, _ in docs for w in set(t))
N = len(docs)
def vec(t):
    tf = Counter(t); v = {w: (1 + math.log(n)) * math.log((N + 1) / (df.get(w, 0) + 1)) for w, n in tf.items()}
    s = math.sqrt(sum(x * x for x in v.values())) or 1
    return {w: x / s for w, x in v.items()}
V = [(vec(t), lab) for t, lab in docs]
inv = defaultdict(list)
for i, (v, _) in enumerate(V):
    for w, x in v.items(): inv[w].append((i, x))
def predict(t, skip=None, k=7):
    q = vec(t); sc = Counter()
    for w, x in q.items():
        for i, y in inv.get(w, []):
            if i != skip: sc[i] += x * y
    vote = Counter()
    for i, s in sc.most_common(k): vote[V[i][1]] += s * (1.5 if i >= len(train) else 1)
    return (vote.most_common(1)[0] if vote else (None, 0))
hit = sum(predict(t, skip=i)[0] == lab for i, (t, lab) in enumerate(train))
cat2dom = {c['id']: d['id'] for d in ont['domains'] for c in d['categories']}
dhit = sum(cat2dom.get(predict(t, skip=i)[0]) == cat2dom[lab] for i, (t, lab) in enumerate(train))
print(f'leave-one-out on {len(train)} profiled: category {hit / len(train):.0%}, domain {dhit / len(train):.0%}')
out = []
for v in ver:
    if v['cid'] in prof or v['cid'] in ever or v.get('verdict') not in ('include', 'unsure'): continue
    lab, s = predict(tok(text(v)))
    if not lab: continue
    out.append({'cid': v['cid'], 'name': v['name'], 'website': v.get('website'), 'status': v.get('status') or 'active',
                'parent': v.get('parent') if v.get('parent') not in (None, 'None', '') else None,
                'hq_city': v.get('hq_city'), 'hq_country': v.get('hq_country'), 'kind': v.get('kind'),
                'focus': v.get('one_liner'), 'notes': f"Listed from discovery and verification only; not profiled. Segment noted at verification: {v.get('segment') or '—'}. Category inferred automatically.",
                'tier': v.get('tier'), 'aliases': [a for a in (v.get('aliases') or []) if a != v['name']], 'angles': v.get('angles') or [],
                'primary_category': lab, 'categories': [lab], 'stage': 'Unknown', 'employees_bin': 'unknown',
                'confidence': 'listed', 'profiled': False, 'sources': [v['evidence_url']] if v.get('evidence_url') else []})
json.dump(out, open(P('profiles', 'listed.json'), 'w'), ensure_ascii=False, indent=1)
print(len(out), 'listed-only companies written', Counter(cat2dom[o['primary_category']] for o in out).most_common(5))
