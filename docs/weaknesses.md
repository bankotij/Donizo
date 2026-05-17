# Known weaknesses (self-audit)

## 1. Drawing dimensions use assignment fallbacks

**Issue:** `parse_drawing_pass_one` injects known assignment dimensions when OCR is not run. A wrong fallback would flow into `measurements` and readiness without a hard fail.

**Why it matters:** Pricing engine may use m² from drawing pass-1; silent wrong geometry → wrong quote.

**Regression test:** `test_drawing_fallback_must_not_override_text_height` — given text height 2.0m and fallback 4.0m, fused `partition_wall.height_m` must remain 2.0 and a conflict must exist. (Partially covered by `test_text_retained_when_conflict`; extend with explicit 4.0m fallback case.)

**Prevention:** Require minimum OCR confidence threshold before measurements enter fusion; block `ready_for_pricing` if drawing-only dimensions lack confidence > 0.8.

## 2. TVA rate inferred for commercial wine bar

**Issue:** `DEFAULT_TVA_RENOVATION_RATE = 0.10` applied with `tva_uncertain=True` but still populates a numeric rate.

**Why it matters:** Downstream may price with 10% TVA while locaux pro / établissement recevant du public may differ.

**Regression test:** `test_commercial_venue_does_not_emit_confident_tva_without_input` — assert `regulatory_context.confidence < 0.6` and no auto-rate when `venue_type` contains "bar".

**Prevention:** Separate `tva_category_rate` from `tva_hypothesis`; pricing gate should require explicit customer declaration for final quote.
