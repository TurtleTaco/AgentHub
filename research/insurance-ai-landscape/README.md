# Insurance AI Atlas: field study

Vendors selling AI and enterprise software to insurers (late 2026 snapshot).

- **Live atlas:** https://claude.ai/artifact/GQQTEq2e4HhDotBnJrVejc (private to the owner until shared)
- **Offline copy:** `atlas.html` (self-contained, opens in any browser)

## What's here

| Path | Contents |
|---|---|
| `profiles/companies.json` / `.csv` | 1,283 profiled companies: HQ, founding, headcount, funding, products, customers, tags |
| `profiles/listed.json` | 1,081 verified companies not profiled (one-liner + inferred category) |
| `ontology/ontology.json` | 14 domains, 94 categories, facets, tagging rules |
| `ontology/mindmap.json` | Mind-map tree with company leaves |
| `ontology/takeaways.json` | Key takeaways shown on the overview |
| `domains/*.json`, `domains/industry.json` | Industry 101: per-domain workflows, roles, systems, AI and non-AI tools, glossary |
| `data/atlas_data.json` | Everything the atlas loads |
| `raw/` | Discovery sweeps, candidates, verification verdicts |
| `scripts/` | Merge, classify and build scripts; `template.html` is the atlas page |

## Method, in brief

1. Discovery: 49 search angles → 2,756 raw names → dedupe → verified 2,373.
2. Ontology: three competing proposals, judged, synthesised into 14 domains / 94 categories.
3. Profiling: 1,283 companies profiled by batch agents.
4. Spot fact-check: 642 profiles re-checked (461 corrected or filled). Stopped early on purpose.
5. Listed only: 1,081 companies classified automatically (71% category / 81% domain agreement).
6. Industry 101: per-domain research plus a cross-cutting layer, each checked by a second agent.

## Caveats

Field study, not a fact sheet: about half the profiles are low confidence, funding is disclosed equity only, and listed-only companies have no product or funding data.

## Rebuild

```bash
python3 scripts/build.py
```

## Strategy: "Harvey for insurance"

- Deck: https://claude.ai/artifact/B6vatzWhFzz3KSmv7av69h (private to the owner until shared)
- `strategy/harvey_for_insurance_workflow.json`: research (Harvey, competitors, economics), three strategist proposals, judge synthesis and fact-check corrections
- `strategy/atlas_evidence_pack.json`: atlas numbers fed to the strategists
