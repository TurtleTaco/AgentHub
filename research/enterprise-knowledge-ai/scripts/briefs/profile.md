# Profiling + tagging brief (Enterprise Knowledge AI)

Read first:
- `/home/user/AgentHub/research/enterprise-knowledge-ai/SCOPE.md`
- `/home/user/AgentHub/research/enterprise-knowledge-ai/ontology/ontology_v1_draft.json` (domains → categories with
  ids and definitions; plus `sources`, `models`, `customers`, `surfaces`, `deployment` vocabularies)

Your prompt says whether web search is available and how many searches you may use. Spend searches only where they
matter most: recent (2025-2026) funding, headcount and founding facts for companies you don't know well. Never
search for facts you already know with confidence. If a fetch fails for a host, don't retry it.

For EVERY company in your batch write one object. Be exhaustive on products and capabilities: list every product /
module / named feature, each with its capabilities (short lowercase verb-noun phrases).

```json
{
 "cid": "from batch", "name": "...", "website": "domain or null",
 "scope": "core|adjacent", "status": "active|acquired|defunct", "parent": null,
 "hq_city": null, "hq_country": null, "founded": 2021, "founders": [],
 "employees_bin": "1-10|11-50|51-200|201-500|501-1000|1001-5000|5001+|Unknown", "employees_approx": null,
 "stage": "Bootstrapped|Pre-seed/Seed|Series A|Series B|Series C|Series D+|Growth/PE|Public|Subsidiary/Acquired|Unknown",
 "stage_raw": "as reported", "total_raised_usd_m": null, "total_raised_text": "how the total was derived",
 "last_round": {"type": null, "amount_usd_m": null, "date": "YYYY-MM", "leads": []},
 "valuation_usd_m": null, "investors": [],
 "focus": "<=30 words: what company knowledge it captures and what AI it turns it into",
 "problem": "<=20 words: the problem for the buyer",
 "products": [{"name": "...", "description": "<=25 words", "capabilities": ["..."]}],
 "capabilities": ["union of all capabilities, plus any not tied to a named product"],
 "captures": ["subset of ontology.sources"],
 "customers": ["subset of ontology.customers"],
 "surfaces": ["subset of ontology.surfaces"],
 "deployment": ["subset of ontology.deployment, only if known"],
 "ai_approach": "<=30 words", "integrations": [], "customers_named": [],
 "differentiators": ["<=15 words each, 1-3 items"], "news": ["YYYY-MM: event (2024-2026 only)"],
 "primary": "ONE category id = main focus", "categories": ["all category ids it is genuinely active in, primary first"],
 "model": "one of ontology.models ids", "unique_angle": "<=15 words: how it differs from peers in its primary category",
 "verra": "direct|partial|none",
 "verra_reason": "<=20 words, only if direct/partial",
 "ontology_gap": null,
 "confidence": "high|medium|low",
 "sources": ["URLs actually seen in this batch's evidence or your searches; never invented URLs"],
 "notes": "conflicts, unverified items, what came from model knowledge"
}
```

Rules
- Never invent numbers, names or URLs. Unknown → null / "Unknown" / []. Prefer null over a guess.
- `confidence`: high = you know it well or search confirmed; medium = partly confirmed; low = mostly inferred.
- Public companies: stage "Public", total_raised null unless meaningful. Acquired: stage "Subsidiary/Acquired", parent set.
- Incumbents (Microsoft, Google, Salesforce...): profile ONLY the relevant knowledge-AI products; employees = company's.
- `verra`: "direct" = institutional memory over a firm's own past work that answers and drafts deliverables, for
  professional-services or similar knowledge firms; "partial" = shares one of Verra's jobs (enterprise memory/search,
  drafting from past work, PS/finance vertical memory); else "none".
- `ontology_gap`: if no category fits the company's main job well, describe the missing category in <=12 words.
- If a company does not exist, is a duplicate, or is out of scope, still output it with "scope": "out" and a reason in notes.
- Use only your private scratch folder. Write output incrementally (every ~8 companies) and validate JSON at the end.

Final reply under 60 words: count profiled, count low confidence, count out-of-scope, ontology gaps noticed.
