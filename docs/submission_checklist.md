# Submission checklist

## Code-complete (in repo)

- [x] Git repository with milestone commit history
- [x] Pydantic `ScopeBrief` schema with provenance, conflicts, readiness
- [x] Deterministic French text extractor (no API key required)
- [x] Two-pass drawing parser (`floor_plan.png` detected)
- [x] Anthropic / OpenAI / Gemini vision providers (live Anthropic run documented)
- [x] Audio extractor scaffold (injectable transcriber)
- [x] Cross-modal fusion with conflict preservation
- [x] Task-level `materials[]` populated from catalog
- [x] Ranked `clarifying_questions` (must-have drainage first; `ignore` last)
- [x] Versioned fields (`title_v`, `description_v`, `existing_state_v`, `target_state_v`)
- [x] Eval harness + `data/ground_truth.json`
- [x] `outputs/scope_brief.json` + `outputs/eval_results.json`
- [x] pytest suite (no live API dependency)
- [x] Documentation under `docs/` including `MIGRATION.md`, `reasoning_trace.md`, `ai_conversation_history.md`
- [x] Weakness regression tests in `tests/test_weakness_regressions.py` (executable, not prose-only)
- [x] Anthropic console screenshot in `docs/screenshots/anthropic-console-usage.png`

## Manual (your action)

- [ ] Push repository to GitHub (private or public per instructions)
- [ ] Open a single PR if using private-repo workflow
- [ ] Grant read access to **mohak@donizo.com** and **adrien@donizo.com**
- [ ] Record **~5 minute Loom** walkthrough (architecture, live run, known limits)
- [ ] Paste Loom link in submission email
- [ ] Confirm **AI assistance disclosed** (`docs/ai_conversation_history.md`)
- [ ] Confirm deadline / timezone with Donizo
- [ ] Attach or grant access to **input photos + drawing** if reviewers must re-run vision (large binaries not in git)
- [ ] Keep `.env` local only — never commit API keys

## Email submission template

**Subject:** Donizo Scope Modeling Engineer — [Your name]

**Body:**
- GitHub repo URL
- Loom URL
- Note: live Anthropic vision run on N photos; final pricing blocked on drainage confirmation by design
- Offer to share redacted billing screenshot separately if needed

## Quick verify before send

```bash
pytest
python -m donizo_scope.cli run --input data/input --output outputs/scope_brief.json
python -m donizo_scope.cli eval --scope outputs/scope_brief.json --ground-truth data/ground_truth.json --output outputs/eval_results.json
```

Expected: tests green; eval 12/12; `ready_for_pricing: false`, `ready_for_preliminary_pricing: true` for wine-bar case with drainage blocker.
