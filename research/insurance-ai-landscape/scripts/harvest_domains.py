#!/usr/bin/env python3
"""Save domain explainers from domain-workflow journals into domains/<id>.json. Usage: harvest_domains.py <journal>..."""
import json, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for j in sys.argv[1:]:
    labels = {}
    for line in open(j):
        e = json.loads(line)
        if e['type'] == 'started': labels[e['key']] = e['label']
        if e['type'] != 'result': continue
        lab = labels.get(e['key'], ''); r = e.get('result') or {}
        if lab.startswith('check:') and r.get('corrected', {}).get('steps'):
            d = dict(r['corrected']); did = lab.split(':', 1)[1]; d['id'] = did
            d['review'] = {'verdict': r.get('verdict'), 'issues': r.get('issues')}
            json.dump(d, open(os.path.join(ROOT, 'domains', did + '.json'), 'w'), indent=1, ensure_ascii=False)
            print(did, len(d['steps']), 'steps', r.get('verdict'), len(r.get('issues') or []), 'issues', len(d.get('sources') or []), 'sources')
        elif lab == 'cross-cut' and r:
            json.dump(r, open(os.path.join(ROOT, 'domains', '_cross.json'), 'w'), indent=1, ensure_ascii=False); print('cross-cut saved')
