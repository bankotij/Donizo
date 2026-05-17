# Reasoning trace

## Problem framing

Donizo needs a **typed contract** between messy multimodal contractor input and a deterministic pricing engine. The assignment wine-bar shower job is a thin slice: enough to prove schema, provenance, fusion conservatism, evals, and failure handling — not a full MLOps platform.

The customer brief arrived as four modalities at ~5pm with ~1 hour to a structured proposal. That SLA shaped every major decision: **text must work without keys**, vision/drawing enrich but must not silently override scope the customer stated in writing, and **pricing readiness must explain blockers** rather than emit a false “ready” flag.

---

## Why deterministic text extraction is the backbone

**Considered:** End-to-end LLM extraction on all modalities.

**Chosen:** Regex/rules French parser (`french_rules_v1`) as the authoritative path for counts, materials named in prose, Ø100 evacuation, chauffe-eau scope, and partition height.

**Why:**
- Reproducible for evals and regression tests without API spend.
- Explainable provenance (`modality=text`, high confidence when phrases match).
- Idempotent replays: same input → same structured observations.

**Production parallel — payment callbacks:** In ticketing/checkout systems, duplicate payment callbacks and async workers taught us that **side-effecting steps must be idempotent**. Text extraction is our idempotent “ledger entry” for scope. Vision and drawing are advisory layers that may be retried or swapped without changing shower count=2 unless a `ConflictRecord` is recorded.

**Should have asked the contractor instead of inferring:**
- Exact shower kit spec (tray vs walk-in, accessibility).
- Whether “vestiaires” implies lockers/benches beyond showers.
- Written confirmation that existing Ø100 is usable for two new fixtures.

---

## Why vision enriches initial state but must not override customer scope

**Considered:** Single multimodal model merging everything.

**Chosen:** Anthropic/Gemini/OpenAI vision returns `VisionObservation` per photo; fusion **appends** photo observations to `existing_state` but keeps **text provenance** for `shower_spec`, partition height, drain diameter, and task list.

**Why:**
- Photos prove substrate (stone walls, narrow corridor, no visible floor drain) — critical for risk and questions.
- Photos do **not** prove requested work quantity; customer text “2 douches” wins.
- When photo contradicts drawing on drain visibility, we keep both as `ConflictRecord` + must-have question — never last-writer-wins.

**Live run lesson (5 photos, Anthropic `claude-sonnet-4-6`):** Vision enriched `existing_state` with Haussmann-era stone and utility character. `photo_02` often reported no floor drain → supports blocking drainage tie-in question even when text mentions “récupérer évacuation 100” without coordinates.

**Should have asked:** Which wall hosts the existing stack; photos of the connection point before pricing drain run.

---

## Why drawing parsing is two-pass — and where it fails

**Considered:** One-shot VLM on the floor plan.

**Chosen:**
- **Pass 1:** geometry, dimensions, labels, uncertain readings (low-level).
- **Pass 2:** walls, openings, fixture layout, drain hypothesis (semantics).

**Why:** Mirrors quantity surveyor workflow — separate “what is ink on paper” from “what we think it means.”

**Honest limitation:** OCR is not wired. With `floor_plan.png` present we record `source=floor_plan.png` in provenance but dimensions may still be assignment fallbacks until OCR lands. **This is the weakest part of the pipeline** (see Kill your darling).

**Should have asked:** Are sketch dimensions to scale? Who validated the drain marker on site?

---

## Why final pricing is blocked on drainage tie-in / access

**Chosen behavior:**
- `ready_for_pricing = false` when must-have questions block (e.g. Ø100 tie-in location / wall opening path not confirmed).
- `ready_for_preliminary_pricing = true` when core job type, shower count, and scope lines exist but blockers are explicit.

**Why:** Downstream pricing on drain routing without confirmed tie-in creates rework and liability. Text says “ouverture mur” and “évacuation 100” but not **where** on the wall or whether the stack is reachable. Vision may not show a drain grate. Drawing gives a hypothesis only.

**Criteria explicitly failed:** `no_unresolved_pricing_blockers` while fusion must-have drainage question ranks first.

**Should have asked:** Site visit photo of opened wall section or as-built drainage plan.

---

## Why preliminary pricing is still allowed

Preliminary pricing is not “guess the price.” It is **quote with stated assumptions and excluded line items** until blockers clear. `PricingReadiness.explanation` documents that distinction for the contractor inbox at 6pm.

---

## Idempotency → provenance and conflict preservation

| Production lesson | Extraction mapping |
|-------------------|-------------------|
| Duplicate payment callbacks | Re-running text extractor does not duplicate tasks; stable `task_id` |
| Unsafe state transitions | Fusion never deletes conflicting evidence |
| Retry storms | Vision provider fallback chain; failures surface as warnings not silent empty scope |

`ConflictRecord` + `Evidence` are the audit trail equivalent of payment event logs.

---

## Tracing / runbooks → evidence trails

In production debugging, tracing and runbooks reduced tribal knowledge. Here:
- `extraction_metadata.extractors_used` = which code paths ran.
- Per-field `extractor_id` and `capture_id` (e.g. `photo_01`, `floor_plan`) = span attributes.
- `rank` on clarifying questions = triage order for human review.

A pricing analyst should answer “why is this blocked?” from JSON alone.

---

## Schema contracts → migration safety

**v0.1** shower-centric models. **v0.2** added `FacadeScope` for ravalement without removing shower fields — facade jobs set `shower_spec=null`, `room_count=0`.

**Versioned fields:** Flat `title` / `description` / `existing_state` / `target_state` remain for downstream compatibility. Parallel `title_v`, `description_v`, `existing_state_v`, `target_state_v` use `VersionedField` with `version`, `provenance`, `history[]` for mutable-field contract.

Facade migration tests prove old paths still pass — same discipline as API versioning when pricing consumes `ScopeBrief`.

---

## Task materials vs global materials

Global `materials[]` is the catalog; each `task.materials[]` carries the subset needed to price that line. Quantities stay `null` unless text/drawing supports them (e.g. 2 shower kits when count=2). Safety group on water heater is **low confidence / assumption** — not invented as fact.

---

## Question ranking

`must_have` + `blocks_pricing` + drainage tie-in question sorts first. `ignore` severity used once for cosmetic placo finish — last in list, never blocks pricing.

---

## Kill your darling

**Least confident:** Drawing pass-1 dimensions when OCR is not run — assignment fallbacks can look like measured truth in `measurements[]`.

**Next validation:** PaddleOCR on `floor_plan.png`; compare to site tape; MAPE > 15% → block drawing measurements from readiness.

**Invalidate if:** On-site dims disagree > 0.3m — disable fallback path, must-have dimension questions only.

---

## What we would do with another week

- 20–50 job eval corpus with contractor labels.
- Multi-photo quorum for drainage visibility before `blocks_pricing`.
- OCR-backed pass-1 with confidence-gated fusion.
- Pricing-engine consumer tests on `ScopeBrief` semver.
