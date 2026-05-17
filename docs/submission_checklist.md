# Submission checklist — Donizo Scope Modeling Engineer

**Repository:** `https://github.com/bankotij/Donizo.git`  
**Submitter:** Jay Bankoti  
**AI assistance:** Disclosed in `docs/ai_conversation_history.md` (assistance only, not authorship)

---

## Setup

| Item | Status | Notes |
|------|--------|-------|
| Repo initialized from scratch | ✅ Done | Meaningful commit history on `main` |
| Meaningful commits (no squash) | ✅ Done | Schema, extractors, fusion, tests, docs, migration, assets |
| Pydantic v2 | ✅ Done | `schema.py`, validators |
| AI assistance disclosed | ✅ Done | `docs/ai_conversation_history.md` |
| No secrets in repo | ✅ Done | `.env` gitignored; secret scans clean |

---

## Customer input

| Item | Status | Notes |
|------|--------|-------|
| French text | ✅ Done | `data/input/customer_text_fr.txt` |
| Hand drawing | ✅ Done | `data/input/drawing/floor_plan.png` (tracked) |
| 5 photos | ✅ Done | `photo_01.png` … `photo_05.png` (tracked, ~16MB) |

---

## Build / code

| Item | Status | Notes |
|------|--------|-------|
| ScopeBrief / Job schema | ✅ Done | `src/donizo_scope/schema.py` |
| Provenance per field | ✅ Done | modality, capture_id, extractor_id, confidence 0–1 |
| Versioned mutable fields | ✅ Done | `title_v`, `description_v`, `existing_state_v`, `target_state_v` + flat fields |
| Severity enum | ✅ Done | `must_have`, `nice_to_have`, `ignore` |
| Pricing readiness gate | ✅ Done | Explicit criteria + blockers in `readiness.py` |
| Vision: Anthropic | ✅ Done | Real calls; provenance `vision_multimodal_v1:anthropic` |
| Vision: OpenAI | ✅ Done | Real calls on latest multi-provider run |
| Vision: Gemini | ⚠️ Partial | Implemented; 429 quota skip logged (not faked) |
| No fake provider output | ✅ Done | Missing keys / errors fail gracefully |
| Two-pass drawing parser | ✅ Done | `drawing_parser.py` pass-1 + pass-2 |
| Audio scaffold | ✅ Done | Injectable transcriber; `MockTranscriber` for demo |
| Eval ≥10 assertions | ✅ Done | 12 in `data/ground_truth.json` |
| pytest | ✅ Done | 19 tests including weakness + multi-provider |
| Weakness regression tests | ✅ Done | `tests/test_weakness_regressions.py` |
| Facade migration commit | ✅ Done | `08500a9` + `docs/MIGRATION.md` |

---

## Output (`outputs/scope_brief.json`)

| Item | Status | Notes |
|------|--------|-------|
| title / description | ✅ Done | |
| Ordered tasks + point A / B | ✅ Done | |
| Task materials populated | ✅ Done | Partition, drain, showers, WH tasks |
| Global materials BOM | ✅ Done | `materials[]` catalog |
| Assumptions + provenance | ✅ Done | |
| Exclusions | ✅ Done | |
| Ranked clarifying questions | ✅ Done | must_have drainage first; `ignore` last |
| Initial / target state | ✅ Done | Vision-enriched existing state |
| Confidence / provenance | ✅ Done | Per field and task |
| Missing info surfaced | ✅ Done | Drainage tie-in must_have blocker |
| `ready_for_pricing` | ✅ Done | `false` (intentional) |
| `ready_for_preliminary_pricing` | ✅ Done | `true` with blockers listed |

---

## Documentation (`docs/`)

| File | Status |
|------|--------|
| weaknesses.md | ✅ Done |
| predictions.md | ✅ Done |
| MIGRATION.md | ✅ Done |
| reasoning_trace.md | ✅ Done |
| tradeoff_sliders.md | ✅ Done |
| regulatory_citations.md | ✅ Done |
| adversarial_cases.md | ✅ Done |
| failure_modes.md | ✅ Done |
| cost_and_routing.md | ✅ Done |
| code_ownership.md | ✅ Done |
| ai_conversation_history.md | ✅ Done |
| hire_2.md | ✅ Done |
| rollout.md | ✅ Done |
| whats_missing.md | ✅ Done |
| submission_checklist.md | ✅ Done |
| screenshots/anthropic-console-usage.png | ✅ Done |

---

## Migration (façade / ravalement)

| Item | Status | Notes |
|------|--------|-------|
| Schema evolution commit | ✅ Done | `feat: evolve schema for facade renovation migration` |
| Prior tests pass | ✅ Done | Shower + facade tests |
| MIGRATION.md | ✅ Done | Generalized / added / deprecated explained |

---

## Manual — submitter only

| Item | Status |
|------|--------|
| Push to GitHub | 🧍 Manual |
| Single PR (if required) | 🧍 Manual |
| Grant access mohak@donizo.com, adrien@donizo.com | 🧍 Manual |
| Loom &lt; 5:30 | 🧍 Manual |
| Submission email (repo + Loom + AI disclosure) | 🧍 Manual |

---

## Quick verify (reviewer or submitter)

```bash
pytest
python -m donizo_scope.cli run --input data/input --output outputs/scope_brief.json
python -m donizo_scope.cli eval --scope outputs/scope_brief.json --ground-truth data/ground_truth.json --output outputs/eval_results.json
```

**Expected:** pytest green; eval 12/12; final pricing `false`; preliminary `true`; multi-provider vision with Anthropic + OpenAI (Gemini may warn on quota).
