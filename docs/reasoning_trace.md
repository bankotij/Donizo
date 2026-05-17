# Reasoning trace

## Problem framing

Donizo needs a **typed contract** between messy multimodal contractor input and a deterministic pricing engine. The assignment wine-bar shower job is a thin slice: enough to prove schema, provenance, fusion conservatism, evals, and failure handling — not a full MLOps platform.

## Architecture choices

### Pydantic v2 as the contract layer

**Considered:** JSON Schema only, protobuf, custom dataclasses.

**Chosen:** Pydantic v2 with explicit `Provenance` on fields and `ScopeBrief` as the export artifact.

**Why:** Downstream pricing needs validation, versioning, and JSON serialization today; Python ecosystem fit for a founding team; validators enforce confidence bounds and question severity.

**Should have asked contractor:** Which fields are legally binding vs indicative in a quote PDF?

### Deterministic text first, vision optional

**Considered:** End-to-end LLM extraction.

**Chosen:** Regex/rules French parser + optional provider vision.

**Why:** 5pm → 1h SLA implies text must work offline; LLM adds cost/latency variance; provenance stays explainable.

**Production parallel (ticketing/checkout):** Duplicate payment callbacks taught us **idempotent, replay-safe steps** — text extraction is our idempotent base path; vision is an enhancement that must not overwrite higher-trust text without recording conflict.

### Two-pass drawing parser

**Considered:** Single-shot VLM on drawing.

**Chosen:** Pass-1 geometry/primitives, Pass-2 semantics — honest fallbacks when OCR unavailable.

**Why:** Separates "what is on paper" from "what we think it means," mirroring human quantity surveyor workflow.

**Should have asked:** Are annotated dimensions to scale or sketch-only?

### Fusion preserves conflicts

**Considered:** Last-writer-wins merge.

**Chosen:** `ConflictRecord` + `Evidence` + must-have questions when pricing impact is high.

**Why:** Production debugging (tracing entities across lifecycle) showed silent overwrites cause expensive rework — same lesson applied to drain visibility vs drawing hypothesis.

### Pricing readiness as explicit criteria

**Considered:** Single boolean from model confidence.

**Chosen:** `ReadinessCriterion` list with blockers.

**Why:** Backend/platform contracts — pricing team needs to know *why* not ready, not just "low confidence."

## Concrete production examples informing decisions

1. **Ticketing/checkout idempotency:** Vision provider retries must not duplicate tasks; fusion uses stable `task_id` and records conflicts instead of duplicating scope lines.

2. **Tracing/runbooks:** `extraction_metadata.extractors_used` and per-field `extractor_id` mirror trace spans — supports "which model said drain visible?"

3. **Schema migrations:** Facade `FacadeScope` added in v0.2 without breaking shower tests — same discipline as API versioning for downstream pricing.

## Kill your darling

**Least confident component:** Drawing pass-1 fallback dimensions when no image OCR runs. We are effectively **encoding assignment priors** as if they were measured.

**Next validation:** Run OCR (e.g. PaddleOCR) on actual floor plan scan; compare pass-1 output to manual QS takeoff; measure measurement field error rate. If MAPE > 15%, block drawing-sourced measurements from pricing readiness until confirmed on site.

**Invalidate if:** On-site tape measure disagrees with fallback > 0.3m on any axis — then disable fallback path entirely and require `must_have` dimension questions only.
