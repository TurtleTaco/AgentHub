# Verification brief

Read `/home/user/AgentHub/research/consulting-ai-market/SCOPE.md` first.

Web search is NOT available in this phase (the per-turn budget was spent on discovery). Do not call WebSearch
or WebFetch. Verify each candidate using:
1. the record's own evidence (`evidence_urls`, `one_liners`, `notes`, `found_by`) gathered by search during discovery;
2. your own knowledge;
3. cross-checks against the full candidate list at
   `/home/user/AgentHub/research/consulting-ai-market/data/candidates.json` (for duplicates across batches).

For EVERY record in your batch output one verdict object:

```json
{
  "key": "K0123",
  "name": "as given",
  "canonical_name": "correct company/product name",
  "verdict": "keep | exclude",
  "exclude_reason": null | "out_of_scope" | "not_a_company" | "duplicate" | "defunct_before_2024" | "doubtful_existence" | "legal_only" | "big_tech_or_lab" | "consulting_firm",
  "duplicate_of": null | "K0456",
  "scope": "core | adjacent",
  "status": "active | acquired | defunct",
  "parent": null | "acquirer name",
  "website": "corrected bare domain or null",
  "existence": "evidence | known | plausible | doubtful",
  "one_liner": "<=20 words, what it does for consulting/PS work",
  "notes": "short: corrections, acquisition year, rename, why excluded"
}
```

Rules
- `existence`: "evidence" if the record has a search-found evidence URL that plausibly matches; "known" if you know
  the company; "plausible" if it fits the evidence but you can't confirm; "doubtful" if it looks invented, confused
  (a feature or article title, not a company) or mismatched. Exclude only if doubtful AND no evidence URL.
- Core vs adjacent follows SCOPE.md. Re-decide; agents were inconsistent.
- Exclude: legal-only AI; Microsoft/Google/Salesforce/Atlassian/Adobe/Canva/Notion-class big-tech products; foundation
  labs; generic automation (Zapier/Make class); consulting firms themselves (Accenture, Deloitte...) — but KEEP AI-native
  consultancies and AI boutiques; generic consumer tools with no professional-services angle.
- KEEP incumbents whose product directly serves the field (think-cell, Intapp, FactSet Pitch Creator, PitchBook,
  CB Insights, Thomson Reuters' accounting AI brands, etc.) as adjacent or core as fitting.
- Acquired brands still sold under their own name: keep, status "acquired", parent set.
- Duplicates: keep the best record, mark others `duplicate_of`.
- Use your own scratch folder only (given in your prompt). Never write to other agents' files.

Write a JSON array to your output path. Validate it parses (python3 -c "import json;json.load(open(PATH))").
Final reply under 80 words: counts kept core / kept adjacent / excluded, and anything surprising.
