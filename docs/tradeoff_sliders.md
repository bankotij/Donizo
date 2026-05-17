# Tradeoff sliders (founder positions)

## 1. Cost vs accuracy

**Decision:** Yes, trade ~5% field-level accuracy for ~50% cost reduction **on non-critical fields** (finishes, decorative labels, non-structural photo tags). **No trade** on shower count, drain diameter, regulatory blockers, or structural openings.

**Line:** Cap routine jobs at ~€0.80 multimodal cost (see `cost_and_routing.md`). If estimated error on a must-have field exceeds 10%, escalate to second model or human QS — never silently accept.

## 2. Latency vs robustness

**Decision:** Target **90s P95 at ~99% successful completion** for full multimodal run, not 30s at 90%.

**Why:** Contractor deadline is ~1 hour; 60–90s structured brief is acceptable if completeness and blockers are right. Fast wrong quotes destroy trust faster than slow right ones with explicit questions.

## 3. Schema strictness vs evolvability

**Decision:** **Medium-strict** task_type enum + extension via `TaskType.OTHER` and `facade_scope` sidecar models. Do not freeze a 200-term ontology today.

**Why:** Domain expert in 3 months will split "placo partition" from "doublage" — we need additive schema (v0.2 facade) not stringly-typed soup. Strict on provenance + readiness; loose on trade vocabulary until corpus exists.
