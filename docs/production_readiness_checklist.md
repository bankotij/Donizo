# Production / Submission Readiness Checklist

**Audit date:** 2026-05-18  
**Submitter:** Jay Bankoti  
**Repo:** `https://github.com/bankotij/Donizo.git` (branch `main`, not pushed at audit time)

## Verdict

| Dimension | Result |
|-----------|--------|
| **Overall status** | **Ready with manual steps** |
| **Assignment submission readiness** | **94/100** |
| **Production-readiness quality** | **78/100** |
| **P0 blockers** | None |
| **P1 important gaps** | Gemini live 429; default 2-photo vision cap; drawing OCR not wired; narrow eval |
| **P2 polish** | Optional 5-photo run; OpenAI console screenshot; reasoning_trace length borderline |

---

## 1. Assignment submission readiness

| Item | Status | Evidence |
|------|--------|----------|
| Repo initialized from scratch | ✅ Done | `git log` from scaffold commit |
| Meaningful git history | ✅ Done | 20+ milestone commits, facade migration separate |
| Remote configured | ✅ Done | `origin` → `https://github.com/bankotij/Donizo.git` |
| Branch `main` | ✅ Done | |
| Single PR possible | ✅ Done | Linear history on `main` |
| Pydantic v2 schema | ✅ Done | `src/donizo_scope/schema.py` |
| 5 photos tracked | ✅ Done | `photo_01`–`photo_05.png` (~16MB) |
| Floor plan tracked | ✅ Done | `floor_plan.png` (~2.6MB) |
| French text | ✅ Done | `data/input/customer_text_fr.txt` |
| `outputs/scope_brief.json` | ✅ Done | Committed, regenerated on audit |
| `outputs/eval_results.json` | ✅ Done | 12/12 pass |
| Tests pass | ✅ Done | 19 pytest tests |
| Eval passes | ✅ Done | 100% on ground truth |
| AI conversation history | ✅ Done | `docs/ai_conversation_history.md` (assistance only; Jay Bankoti owner) |
| No secrets committed | ✅ Done | Secret scan clean; `.env` ignored |
| README setup | ✅ Done | venv, install, run, eval commands |
| Assignment docs (14) | ✅ Done | All required `docs/*.md` present |
| `docs/submission_checklist.md` | ⚠️ N/A | Removed per repo policy (assignment list only); README has verify commands |
| Loom | 🧍 Manual | Not in repo |
| Repo access grant | 🧍 Manual | mohak@donizo.com, adrien@donizo.com |
| Submission email | 🧍 Manual | |

---

## 2. Core system readiness

| Item | Status | Notes |
|------|--------|-------|
| CLI from clean setup | ✅ Done | `pip install -e ".[dev]"` + optional `[providers]` |
| Extraction without API keys | ✅ Done | Text + drawing path; tests mock vision |
| Live providers when keyed | ✅ Done | Anthropic + OpenAI on audit run |
| Missing keys graceful | ✅ Done | `MissingAPIKey` / skip with message |
| Quota errors graceful | ✅ Done | Gemini 429 logged, run continues |
| No fake provider output | ✅ Done | |
| Provenance per field | ✅ Done | modality, capture_id, extractor_id, confidence |
| Confidence 0–1 | ✅ Done | Validators on schema |
| Versioned fields | ✅ Done | `title_v`, `description_v`, `existing_state_v`, `target_state_v` |
| Pricing gate explicit | ✅ Done | `readiness.py` criteria list |
| Final pricing blocked (drainage) | ✅ Done | `ready_for_pricing: false` |
| Preliminary with blockers | ✅ Done | `ready_for_preliminary_pricing: true` |
| Task materials populated | ✅ Done | 2–4 materials per relevant task |
| Questions ranked | ✅ Done | must_have drainage rank 1 |
| `ignore` non-blocking only | ✅ Done | Placo finish color, rank last |
| Conflicts preserved | ✅ Done | `ConflictRecord` in metadata |
| Assumptions / exclusions | ✅ Done | With provenance |

---

## 3. Multimodal readiness

| Item | Status | Notes |
|------|--------|-------|
| Text: 2 showers, vestiaires, placo 2m, not full height | ✅ Done | Deterministic parser |
| Text: wall opening, Ø100, chauffe-eau | ✅ Done | |
| Drawing pass 1 + pass 2 | ✅ Done | `drawing_parser.py` |
| Uses `floor_plan.png` | ✅ Done | CLI: `source: floor_plan.png` |
| Drawing OCR | ⚠️ Partial | Honest fallbacks; dimensions not OCR-derived |
| Anthropic vision | ✅ Done | Live; provenance in output |
| OpenAI vision | ✅ Done | `gpt-4o` per `.env.example` (not GPT-5 label) |
| Gemini vision | ⚠️ Partial | Implemented; **429 quota** on audit run |
| ≥2 photos real providers | ✅ Done | 2 photos × Anthropic + OpenAI = 4 calls |
| Audio scaffold + MockTranscriber | ✅ Done | Not wired into default CLI path |

**Latest audit CLI (2026-05-18):**

```
✓ Vision extraction (multi): 4 observation(s) from [anthropic, openai] — photos [photo_01, photo_02]
⚠ Vision provider skipped: gemini/photo_01, photo_02 (429 RESOURCE_EXHAUSTED)
Pricing ready: False (preliminary: True)
```

---

## 4. Eval readiness

| Item | Status | Notes |
|------|--------|-------|
| ≥10 assertions | ✅ Done | 12 in `ground_truth.json` |
| `eval_results.json` committed | ✅ Done | |
| Precision/recall per field type | ✅ Done | In eval output |
| Failed assertions reported | ✅ Done | None failing |
| Narrow-eval caveat | ✅ Done | `docs/predictions.md` |
| No overclaim on general understanding | ✅ Done | Documented |

---

## 5. Documentation readiness

| Doc | Status |
|-----|--------|
| weaknesses.md | ✅ Done (+ executable tests in `tests/test_weakness_regressions.py`) |
| predictions.md | ✅ Done |
| MIGRATION.md | ✅ Done |
| reasoning_trace.md | ⚠️ Partial (~144 lines; substantive but shorter than ideal 2–3 printed pages) |
| tradeoff_sliders.md | ✅ Done |
| regulatory_citations.md | ✅ Done (real URLs; TVA flagged uncertain for bar) |
| adversarial_cases.md | ✅ Done |
| failure_modes.md | ✅ Done |
| cost_and_routing.md | ✅ Done (routing, € estimates, degraded mode, Anthropic screenshot) |
| code_ownership.md | ✅ Done |
| ai_conversation_history.md | ✅ Done (no Cursor as author) |
| hire_2.md | ✅ Done |
| rollout.md | ✅ Done |
| whats_missing.md | ✅ Done |

Screenshot: `docs/anthropic-console-usage.png` (redact IDs before external share).

---

## 6. Migration readiness

| Item | Status | Notes |
|------|--------|-------|
| Separate migration commit | ✅ Done | `08500a9` |
| Façade / ravalement | ✅ Done | `FacadeScope`, `build_facade_scope_brief` |
| Scaffolding, no rooms, street-facing | ✅ Done | |
| déclaration préalable, ABF, copropriété | ✅ Done | |
| Prior tests pass | ✅ Done | `test_facade_migration.py` |
| MIGRATION.md | ✅ Done | |

---

## 7. Security / secret readiness

| Check | Status |
|-------|--------|
| `sk-ant` in tracked files | ✅ None |
| API key literals in repo | ✅ Only empty placeholders in `.env.example` |
| `.env` ignored | ✅ Yes |
| Console screenshot | ⚠️ Review/redact account identifiers before share |
| Tokens in `scope_brief.json` | ✅ None observed |

---

## 8. Git readiness

| Item | Status |
|------|--------|
| `origin` | ✅ `https://github.com/bankotij/Donizo.git` |
| Branch | ✅ `main` |
| Working tree | ✅ Clean after audit commit |
| Assets + outputs tracked | ✅ Yes |
| Ready to push | ✅ Yes (after manual approval) |

---

## 9. Manual-only remaining actions

1. `git push -u origin main`
2. Open single PR if Donizo requires it
3. Grant read access: **mohak@donizo.com**, **adrien@donizo.com**
4. Record Loom (&lt; 5:30): architecture, multimodal flow, pricing blockers, Gemini quota note
5. Email: repo URL + public Loom link + confirm `docs/ai_conversation_history.md`
6. Confirm submission deadline (timezone)

---

## Severity summary

### P0 — must fix before submission

**None** (audit run).

### P1 — important, acceptable if documented

- Gemini 429 on free tier — documented in CLI, `cost_and_routing.md`, this checklist
- Default `DONIZO_VISION_MAX_PHOTOS=2` — assignment allows ≥2; photos 03–05 available but not in default run
- Drawing parser without OCR — honest in code and docs
- Eval is job-specific, not general renovation benchmark

### P2 — polish

- Run all 5 photos × 3 providers after Gemini billing enabled
- Add OpenAI/Gemini redacted console screenshots
- Expand `reasoning_trace.md` if reviewer expects longer form
