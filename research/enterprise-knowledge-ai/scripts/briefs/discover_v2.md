# Discovery brief (v2, knowledge-based round)

Read `/home/user/AgentHub/research/enterprise-knowledge-ai/SCOPE.md` first.

Web search is exhausted for this turn. Do NOT call WebSearch or WebFetch. Use your own knowledge (training data).
A later round with search will verify, enrich and add 2025-2026 newcomers, so focus on getting the list broad and
correct now.

Rules
- List only companies you are confident exist with a real product. No invented names. If unsure, leave it out.
- Include acquired companies only if acquired 2023 or later (note acquirer + year), and still meaningful.
- Be exhaustive within your slice: well-known leaders, mid-size players, small startups, non-US players, recent
  (2023-2026) startups you know of, and incumbents' named products (as the incumbent company, scope adjacent).
- Do not stray far outside your slice; other agents cover other slices (overlap at the edges is fine).
- Use only your private scratch folder (given in your prompt). Never write to other agents' files.

Output: a JSON array at your output path. Each item:
{"name": "...", "website": "bare domain or null", "one_liner": "<=20 words: what knowledge it captures and what AI it turns it into",
 "segment": "short sub-niche label", "scope": "core|adjacent", "hq_country": "... or null", "evidence_url": null,
 "notes": "source: model knowledge; funding/founded/acquisition facts only if confident"}
Validate the JSON parses. Write early and add as you go (batches of ~25).

Final reply under 100 words: count, the 10 most important names, sub-niches you found that other slices may miss.
