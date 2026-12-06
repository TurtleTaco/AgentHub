# Enterprise Knowledge AI — market map

Companies that use AI to **capture an organization's own knowledge** (content, data, workflows,
conversations, people) and **distill it into AI**. Reference company: Verra (verra.com), one
vertical slice of this market. Research date: December 2026.

## Read first
- `SCOPE.md`: market definition, what counts as in, adjacent or out
- `ontology/ontology.json`: 10 domains → 57 categories, plus the facet vocabularies
- `data/companies.json` / `data/companies.csv`: one row per company (the main output)

## Files
| Path | What |
|---|---|
| `data/companies.json` | Full profiles: HQ, founding, headcount, funding, products + capabilities, tags |
| `data/companies.csv` | Flat version for spreadsheets |
| `data/candidates.json` | Deduped discovery list before profiling |
| `data/excluded_profiling.json` | Dropped at profiling (duplicates, out of scope) |
| `raw/verify/v2-00*-dropped.json` | Earlier consulting-only candidates dropped under the new scope |
| `data/overrides.json` | Category re-tags from ontology gaps (generated) |
| `ontology/ontology.json` | Final ontology (v1) |
| `ontology/mindmap.json` | Domain/category tree with counts, overlaps and the Verra funnel |
| `raw/discovery/` | Discovery agent outputs (one file per market slice) |
| `raw/batches/`, `raw/profiles/` | Profiling inputs and agent outputs |
| `raw/search_todo.md` | Open items for the web-search verification round |
| `site/` | The published atlas page (index.html + companies.json) |
| `scripts/` | Pipeline (below) and agent briefs |
| `archive_v1_consulting/` | First pass, scoped to consulting only (superseded) |

## Pipeline
```bash
python3 scripts/merge_discovery.py      # raw/discovery → data/candidates.json
python3 scripts/make_batches.py 40      # → raw/batches/pNN.json (agents write raw/profiles/pNN.json)
python3 scripts/check_profiles.py       # validate profiles against the ontology
python3 scripts/apply_ontology_gaps.py  # ontology_gap notes → data/overrides.json
python3 scripts/build_dataset.py        # → data/, ontology/mindmap.json, site/
```

## Caveats
- Profiles come mostly from model knowledge (Dec 2026); a web-search round verifies recent
  funding and newcomers. Check `confidence` and `notes` before quoting numbers.
- "Unknown" stage / headcount means not confidently known, not zero.
- Incumbents are profiled only for their knowledge-AI products.

## Published atlas
https://claude.ai/artifact/DJTGShMX2sLP5rpjkMnjV9 (slug 639d7ec3-4724-478e-a53b-bb855ce24b70; republish
`site/index.html` + `site/companies.json` after rebuilding)
