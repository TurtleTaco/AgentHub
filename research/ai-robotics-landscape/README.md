# AI + Robotics landscape (December 2026)

Market map of ~2,600 companies working on AI + robotics: who they are, what they build, how they overlap, and where the white space is for a team strong in data, foundation-model training, RL, post-training, robotics and simulation.

## Start here

| Want to… | Open |
|---|---|
| Browse it all interactively (mind map, overlaps, company table) | `artifact/index.html` (published as a Claude artifact) |
| Read the short version | `reports/01-landscape-summary.md` |
| Understand the 14 domains | `reports/02-domains.md` |
| See the white-space opportunities | `reports/03-white-space.md` |
| Use the data in a spreadsheet | `data/companies.csv` |

## Data files (`data/`)

| File | What it holds |
|---|---|
| `companies.json` / `.csv` | One record per company: HQ, founded, stage, funding, headcount, products, focus areas, target problems, investors, sources |
| `ontology.json` | 3-facet ontology: **domain** (where robots work), **stack layer** (what the company sells), **problem** (what it solves). 42 top-level and 309 sub-nodes, each with a definition |
| `classification.json` | Each company's tags on the 3 facets (up to 3 per facet) + its unique angle |
| `stats.json` | Counts, funding and newcomer share per node; overlap matrices; crowded and sparse nodes |
| `insights.json` | Headline findings, domain briefs, white-space ranking, method and caveats (feeds the artifact) |
| `whitespace_lenses.json` | Raw output of the 6 white-space lenses (proposals + adversarial challenge) |
| `candidates.json` | Every name found during discovery, before profiling |
| `excluded.json` | Names dropped: duplicates, out of scope, not found |

## How it was built

1. **Discover:** 28 segment sweeps + 2 gap-fill rounds by parallel research agents → 2,730 candidates.
2. **Profile:** batches of 12 companies researched on the web. First 101 batches fact-checked by a second agent; skipped after that for speed.
3. **Ontology:** 3 independent proposals → merged → stress-tested twice → final.
4. **Classify:** every company tagged against the ontology.
5. **Analyze:** stats in code; domain briefs; 6 white-space lenses, each challenged by a competitor-hunting agent; ranked synthesis.

## Rebuild

```bash
python3 -W ignore work/merge_profiles.py raw/profiles/*.jsonl   # -> data/companies.*
python3 work/build_stats.py raw/classify/*.jsonl                 # -> data/classification.json, data/stats.json
python3 work/make_brief.py                                       # -> work/landscape_brief.md, work/company_lines.txt
python3 work/assemble_insights.py                                # -> data/insights.json
python3 work/export_artifact.py                                  # -> artifact/data/*
```

`raw/` holds the agent journals (one JSON line per agent result) that every step reads from.

## Caveats

- Funding amounts are known for about a third of companies; headcounts for under half.
- Only 45% of records went through the fact-check pass (first 101 batches); the rest are single-pass web profiles.
- The long tail is not exhausted: the last gap round still found 418 new names.
- Snapshot as of 2026-12-12.
