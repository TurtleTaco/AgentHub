#!/usr/bin/env python3
"""Assemble DATA for the Insurance AI Atlas and inject it into scripts/template.html -> atlas.html.

Inputs (all under research/insurance-ai-landscape/):
  profiles/companies.json      merged, verified company profiles (list)
  ontology/ontology.json       domains -> categories, facets, tagging_rules
  domains/industry.json        {domains:[...], cross:{...}} for the Industry 101 tab
  ontology/takeaways.json      optional list of takeaway strings
Outputs: atlas.html (self-contained), artifact/index.html (fetches atlas_data.json), profiles/companies.csv, ontology/mindmap.json, data/atlas_data.json
"""
import json, os, csv, re, sys, os, itertools, datetime
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, *a)

PALETTE = ['#2563eb', '#0891b2', '#059669', '#65a30d', '#ca8a04', '#ea580c', '#dc2626', '#db2777', '#9333ea', '#4f46e5', '#0f766e', '#b45309', '#7c3aed', '#be123c']
REGION = {
  'North America': ['United States', 'Canada', 'Mexico', 'Bermuda', 'Puerto Rico', 'Cayman Islands'],
  'Europe': ['United Kingdom', 'Germany', 'France', 'Netherlands', 'Switzerland', 'Spain', 'Italy', 'Ireland', 'Belgium', 'Sweden', 'Denmark', 'Norway', 'Finland', 'Austria', 'Poland', 'Portugal', 'Czech Republic', 'Czechia', 'Luxembourg', 'Estonia', 'Lithuania', 'Latvia', 'Hungary', 'Romania', 'Bulgaria', 'Greece', 'Croatia', 'Slovakia', 'Slovenia', 'Ukraine', 'Serbia', 'Iceland', 'Malta', 'Cyprus', 'Belarus', 'Gibraltar', 'Guernsey', 'Jersey', 'Isle of Man', 'Liechtenstein', 'Monaco', 'Russia'],
  'Asia-Pacific': ['India', 'China', 'Japan', 'Singapore', 'Australia', 'New Zealand', 'South Korea', 'Korea', 'Hong Kong', 'Taiwan', 'Indonesia', 'Malaysia', 'Thailand', 'Vietnam', 'Philippines', 'Pakistan', 'Bangladesh', 'Sri Lanka'],
  'Middle East & Africa': ['Israel', 'United Arab Emirates', 'Saudi Arabia', 'South Africa', 'Nigeria', 'Kenya', 'Egypt', 'Turkey', 'Türkiye', 'Qatar', 'Bahrain', 'Morocco', 'Ghana', 'Tunisia', 'Jordan', 'Lebanon', 'Kuwait', 'Oman', 'Mauritius', 'Rwanda', 'Uganda', 'Tanzania'],
  'Latin America': ['Brazil', 'Argentina', 'Chile', 'Colombia', 'Peru', 'Uruguay', 'Costa Rica', 'Panama', 'Ecuador', 'Guatemala', 'Dominican Republic', 'Venezuela', 'Bolivia', 'Paraguay'],
}
C2R = {c: r for r, cs in REGION.items() for c in cs}
def region(country):
    if not country: return 'Unknown'
    return C2R.get(country, 'Other / unknown')

def counter_rows(vals, order=None):
    c = Counter(v for v in vals if v)
    if order: return [[k, c.get(k, 0)] for k in order]
    return [[k, n] for k, n in c.most_common()]

def model_of(delivery, kind):
    d = (delivery or '').lower()
    if kind == 'it_services': return 'services'
    if 'data' in d and 'api' in d and 'saas' not in d: return 'data_api'
    if 'on-prem' in d or 'on prem' in d: return 'hybrid'
    if 'managed service' in d or 'bpo' in d or 'outsourc' in d: return 'managed'
    if 'api' in d and 'saas' not in d and 'platform' not in d: return 'data_api'
    if 'saas' in d or 'cloud' in d or 'platform' in d: return 'saas'
    return 'saas' if kind in ('ai_native',) else 'hybrid'
MODELS = [
  {'id': 'saas', 'name': 'SaaS / cloud platform', 'def': 'Subscription software hosted by the vendor'},
  {'id': 'data_api', 'name': 'Data / API', 'def': 'Data feeds, scores or APIs consumed per call or per record'},
  {'id': 'hybrid', 'name': 'Licensed / hybrid', 'def': 'On-prem or hybrid licences, often with implementation partners'},
  {'id': 'managed', 'name': 'Managed service / BPO', 'def': 'Vendor runs the process or the stack for the insurer'},
  {'id': 'services', 'name': 'IT services & consulting', 'def': 'Projects, system integration, outsourcing'},
]
SHORT = {'distribution': 'Distribution', 'underwriting_pc': 'P&C underwriting', 'property_climate': 'Property & climate', 'pricing_reinsurance_capital': 'Pricing & reinsurance', 'core_admin_billing': 'Core & billing', 'claims_pc': 'P&C claims', 'fraud_siu': 'Fraud & SIU', 'customer_service': 'Customer service', 'life_annuity': 'Life & annuity', 'group_benefits': 'Group benefits', 'health_payer_ops': 'Health payer', 'specialty_lines': 'Specialty lines', 'finance_compliance': 'Finance & compliance', 'data_it': 'Data, IT & services'}
KINDS = [
  {'id': 'ai_native', 'name': 'AI-native'},
  {'id': 'ai_enabled_incumbent', 'name': 'AI-enabled incumbent'},
  {'id': 'non_ai', 'name': 'Non-AI insurance vendor'},
  {'id': 'horizontal_enterprise', 'name': 'Horizontal enterprise platform'},
  {'id': 'it_services', 'name': 'IT services / BPO'},
]

DOMAIN_ORDER = ['product_pricing', 'distribution', 'underwriting_pc', 'underwriting_life', 'policy_admin', 'billing_payments', 'claims_pc', 'claims_life_health', 'fraud_siu', 'customer_service', 'reinsurance_capital', 'finance_compliance', 'health_payer_ops', 'data_it']
def assemble_industry():
    """Combine domains/<id>.json and domains/_cross.json into domains/industry.json (Industry 101 tab)."""
    doms = []
    for did in DOMAIN_ORDER:
        f = P('domains', did + '.json')
        if os.path.exists(f):
            d = json.load(open(f)); d.pop('review', None); doms.append(d)
    cross = json.load(open(P('domains', '_cross.json'))) if os.path.exists(P('domains', '_cross.json')) else {}
    ind = {'domains': doms, 'cross': cross}
    json.dump(ind, open(P('domains', 'industry.json'), 'w'), indent=1, ensure_ascii=False)
    return ind

def norm_parent(p):
    p = re.sub(r'\s*\(.*?\)', '', str(p)).strip()
    p = re.sub(r',?\s+(Inc\.?|Corporation|Corp\.?|Analytics|Technologies|plc|LLC|Ltd\.?|Holdings)$', '', p)
    return p

def main():
    cos = json.load(open(P('profiles', 'companies.json')))
    n_profiled = len(cos)
    if os.path.exists(P('profiles', 'listed.json')): cos += json.load(open(P('profiles', 'listed.json')))
    ont = json.load(open(P('ontology', 'ontology.json')))
    ind = assemble_industry()
    takeaways = json.load(open(P('ontology', 'takeaways.json'))) if os.path.exists(P('ontology', 'takeaways.json')) else []
    facets = {f['id']: f for f in ont['facets']}
    fname = lambda fid, vid: next((v['name'] for v in facets.get(fid, {}).get('values', []) if v['id'] == vid), vid)
    cat2dom = {}
    domains = []
    for i, d in enumerate(ont['domains']):
        dd = {'id': d['id'], 'name': d['name'], 'short': SHORT.get(d['id'], d['name'].split(',')[0][:18]), 'def': d.get('def', ''), 'color': PALETTE[i % len(PALETTE)], 'categories': []}
        for c in d['categories']:
            cat2dom[c['id']] = d['id']
            dd['categories'].append({'id': c['id'], 'name': c['name'], 'def': c.get('def', ''), 'count': 0, 'primary_count': 0})
        domains.append(dd)
    cat_index = {c['id']: c for d in domains for c in d['categories']}
    dom_index = {d['id']: d for d in domains}

    out = []
    aliases = []
    for c in cos:
        if c.get('status') == 'out_of_scope': continue
        cats = [x for x in dict.fromkeys([c.get('primary_category')] + (c.get('categories') or [])) if x in cat_index]
        if not cats: continue
        prim = cats[0]
        doms = list(dict.fromkeys(cat2dom[x] for x in cats))
        rec = dict(c)
        rec.update({
            'primary': prim, 'categories': cats, 'domains': doms, 'primary_domain': cat2dom[prim],
            'region': region(c.get('hq_country')),
            'buyers': [fname('buyer', b) for b in (c.get('buyers') or [])],
            'lines': [fname('line_of_business', l) for l in (c.get('lines') or [])],
            'delivery': [s.strip() for s in re.split(r'[;,/]| and ', c.get('delivery') or '') if s.strip()][:6] if isinstance(c.get('delivery'), str) else (c.get('delivery') or []),
            'differentiators': [c['differentiators']] if isinstance(c.get('differentiators'), str) and c.get('differentiators') else (c.get('differentiators') or []),
            'news': [(' — '.join(x for x in [n.get('date'), n.get('text')] if x)) + (f" ({n['url']})" if n.get('url') else '') if isinstance(n, dict) else str(n) for n in (c.get('news') or [])],
            'model': model_of(c.get('delivery'), c.get('kind')),
        })
        rec.pop('primary_category', None)
        for k in ('founded', 'employees_approx'):
            if rec.get(k) in (0, '', None): rec.pop(k, None)
        for k in ('total_raised_usd_m', 'valuation_usd_m'):
            if rec.get(k) in (0, '', None): rec.pop(k, None)
        for a in c.get('aliases') or []:
            if a and a != c['name']: aliases.append([a, c['cid']])
        out.append(rec)
        for x in cats: cat_index[x]['count'] += 1
        cat_index[prim]['primary_count'] += 1
    for d in domains:
        d['count'] = sum(1 for c in out if d['id'] in c['domains'])
        d['primary_count'] = sum(1 for c in out if c['primary_domain'] == d['id'])

    ids = [d['id'] for d in domains]
    M = {a: {b: sum(1 for c in out if a in c['domains'] and b in c['domains']) for b in ids} for a in ids}
    pc = Counter()
    for c in out:
        for a, b in itertools.combinations(sorted(c['categories']), 2): pc[(a, b)] += 1
    pairs = [{'a': a, 'b': b, 'count': n} for (a, b), n in pc.most_common(60)]
    catRows = []
    for d in domains:
        for c in d['categories']:
            players = [x for x in out if c['id'] in x['categories']]
            prim = [x for x in players if x['primary'] == c['id']]
            catRows.append({'id': c['id'], 'name': c['name'], 'domain': d['id'], 'players': len(players), 'primary_players': len(prim),
                            'specialists': sum(1 for x in prim if len(x['categories']) == 1),
                            'ai_native': sum(1 for x in players if x['kind'] == 'ai_native'),
                            'primary_raised_usd_m': round(sum(x.get('total_raised_usd_m') or 0 for x in prim), 1)})
    acq = defaultdict(list)
    for c in out:
        if c.get('status') == 'acquired' and c.get('parent'):
            yr = None
            m = re.search(r'(20\d\d)', (c.get('stage_raw') or '') + ' ' + (c.get('notes') or ''))
            if m: yr = m.group(1)
            acq[norm_parent(c['parent'])].append({'name': c['name'], 'cid': c['cid'], 'year': yr})
    acquirers = sorted([{'name': k, 'items': v} for k, v in acq.items() if len(v) >= 2], key=lambda a: -len(a['items']))[:24]

    stats = {
        'companies_profiled': sum(1 for c in out if c.get('profiled') is not False),
        'companies_listed': sum(1 for c in out if c.get('profiled') is False),
        'by_region': counter_rows([c['region'] for c in out]),
        'by_country': counter_rows([c.get('hq_country') or 'Unknown' for c in out]),
        'by_stage': counter_rows([c.get('stage') for c in out], ['Pre-seed/Seed', 'Series A', 'Series B', 'Series C', 'Series D+', 'Growth/PE', 'Public', 'Subsidiary/Acquired', 'Bootstrapped', 'Non-profit/Mutual', 'Unknown']),
        'by_employees': counter_rows([c.get('employees_bin') for c in out], ['1-10', '11-50', '51-200', '201-500', '501-1000', '1001-5000', '5001-10000', '10001+', 'unknown']),
        'by_founded': sorted([[str(y), n] for y, n in Counter(c.get('founded') for c in out if c.get('founded')).items()]),
        'by_kind': counter_rows([c.get('kind') for c in out], [k['id'] for k in KINDS]),
        'by_buyer': counter_rows([b for c in out for b in c['buyers']]),
        'by_line': counter_rows([l for c in out for l in c['lines']]),
        'by_model': counter_rows([c['model'] for c in out], [m['id'] for m in MODELS]),
        'top_funded': [c['cid'] for c in sorted([c for c in out if c.get('total_raised_usd_m')], key=lambda c: -c['total_raised_usd_m'])[:25]],
    }
    n_listed = sum(1 for c in out if c.get('profiled') is False)
    n_checked = sum(1 for c in out if c.get('fact_checked'))
    method = {
        'steps': [
            ['Discovery sweep', '49 search angles (value-chain stages, lines of business, regions, ecosystems, award lists) run by parallel agents, including a gap hunt: 2,756 raw names.'],
            ['Dedupe & verify', 'Name/domain/alias dedupe in code, then verification agents checked every candidate for scope, existence, HQ, status, parent, AI posture and tier.'],
            ['Ontology', 'Three independent proposals (value-chain, buyer/job, bottom-up problem clusters), three judges, one synthesis into domains and categories with includes/excludes rules.'],
            ['Profiling & tagging', f'Batch agents profiled {n_profiled:,} companies (HQ, founding, headcount, funding, products, customers, AI approach) and tagged each with one primary and up to three secondary categories.'],
            ['Spot fact-check', f'A second agent re-checked {n_checked:,} profiles, correcting or filling founding year, headcount, funding, status and tags; stopped early by design (this is a field study, not a fact sheet).'],
            ['Listed only', f'{n_listed:,} verified companies were not profiled; they appear with their verification one-liner and an automatically inferred category (71% category / 81% domain agreement on profiled companies).'],
            ['Industry 101', 'Per-domain agents documented the usual workflow, roles, systems of record and the non-AI and AI tools adopted at each step; a second agent cross-checked each domain and the cross-cutting layer.'],
            ['Build', 'A Python build script computed statistics, overlaps, category pairs and acquirer roll-ups for this atlas.'],
        ],
        'facets': [f"{f['name']}: " + ', '.join(v['name'] for v in f['values']) for f in ont['facets']] + [f"Ontology: {len(domains)} domains, {len(cat_index)} categories; rules: " + ' '.join(ont.get('tagging_rules', [])[:3])],
        'caveats': [
            'Funding, headcount and founding year come from public sources and vendor pages; private-company figures are often undisclosed or stale, so treat totals as lower bounds.',
            'Many profiles were written from agent knowledge plus a few searches; about half are marked low confidence. Use them for orientation, not due diligence.',
            'Listed-only companies have no products, funding or headcount; their category is inferred and may be wrong for about 1 in 4.',
            'Tagging is a judgement call: a core-suite vendor touches many categories, so we cap secondary categories at three and count "players" vs "primary players" separately.',
            'Insurers themselves (carriers, MGAs) are excluded unless they license technology to other insurers.',
            'Coverage skews to English-language markets; non-English regions were swept but are under-represented.',
            f'Snapshot as of {datetime.date.today().isoformat()}; the market moves quickly (acquisitions, rebrands, new rounds).',
        ],
        'files': [
            ['research/insurance-ai-landscape/profiles/companies.json', 'profiled companies (JSON)'],
            ['research/insurance-ai-landscape/profiles/listed.json', 'verified but unprofiled companies'],
            ['research/insurance-ai-landscape/profiles/companies.csv', 'flat table of the key dimensions'],
            ['research/insurance-ai-landscape/ontology/ontology.json', 'domains, categories, facets, tagging rules'],
            ['research/insurance-ai-landscape/ontology/mindmap.json', 'mind-map tree with company leaves'],
            ['research/insurance-ai-landscape/domains/industry.json', 'Industry 101: domains, workflows, tools, glossary'],
            ['research/insurance-ai-landscape/raw/', 'raw discovery sweeps, verification verdicts, drafts'],
            ['research/insurance-ai-landscape/scripts/', 'merge, build and workflow scripts'],
        ],
    }
    DATA = {
        'asOf': datetime.date.today().isoformat(), 'stats': stats, 'domains': domains, 'domain_ids': ids, 'domain_matrix': M,
        'pairs': pairs, 'catRows': catRows, 'companies': out, 'acquirers': acquirers, 'models': MODELS, 'kinds': KINDS,
        'aliases': aliases, 'takeaways': takeaways, 'method': method, 'industry': ind,
        'customers': [],
    }
    os.makedirs(P('data'), exist_ok=True)
    json.dump(DATA, open(P('data', 'atlas_data.json'), 'w'), ensure_ascii=False)
    tpl = open(P('scripts', 'template.html')).read()
    payload = json.dumps(DATA, ensure_ascii=False).replace('</script', '<\\/script')
    html = tpl.replace('__DATA__', payload, 1)
    open(P('atlas.html'), 'w').write(html)
    # artifact build: small page that fetches data/atlas_data.json (published beside it as atlas_data.json)
    os.makedirs(P('artifact'), exist_ok=True)
    open(P('artifact', 'index.html'), 'w').write(tpl.replace('__DATA__', 'null', 1))
    # mind map json
    mm = {'name': 'Insurance tech', 'children': [{'name': d['name'], 'id': d['id'], 'children': [{'name': c['name'], 'id': c['id'], 'children': [{'name': x['name'], 'cid': x['cid'], 'primary': x['primary'] == c['id']} for x in out if c['id'] in x['categories']]} for c in d['categories']]} for d in domains]}
    json.dump(mm, open(P('ontology', 'mindmap.json'), 'w'), ensure_ascii=False, indent=1)
    # csv
    cols = ['cid', 'name', 'website', 'kind', 'status', 'parent', 'hq_city', 'hq_country', 'region', 'founded', 'employees_bin', 'employees_approx', 'stage', 'total_raised_usd_m', 'valuation_usd_m', 'primary', 'categories', 'domains', 'buyers', 'lines', 'focus', 'problem', 'unique_angle', 'products', 'customers_named', 'confidence']
    with open(P('profiles', 'companies.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(cols)
        for c in out:
            w.writerow([('; '.join(p['name'] for p in c[k]) if k == 'products' else ('; '.join(map(str, c[k])) if isinstance(c.get(k), list) else c.get(k, ''))) if c.get(k) is not None else '' for k in cols])
    print(f"companies {len(out)}, domains {len(domains)}, categories {len(cat_index)}, pairs {len(pairs)}, acquirers {len(acquirers)}, html {len(html)//1024} KB")

if __name__ == '__main__':
    main()
