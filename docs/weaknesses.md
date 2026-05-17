# Known weaknesses (self-audit)

## 1. Drawing dimensions use assignment fallbacks

**Issue:** `parse_drawing_pass_one` injects known assignment dimensions when OCR is not run. A wrong fallback would flow into `measurements` and readiness without a hard fail.

**Why it matters:** Pricing engine may use m² from drawing pass-1; silent wrong geometry → wrong quote.

**Regression test:** `tests/test_weakness_regressions.py::test_drawing_fallback_must_not_override_text_height` — text height 2.0m vs drawing fallback 4.0m; fused height stays 2.0 and `partition_wall.height_m` conflict is recorded.

**Prevention:** Require minimum OCR confidence threshold before measurements enter fusion; block `ready_for_pricing` if drawing-only dimensions lack confidence > 0.8.

## 2. TVA rate inferred for commercial wine bar

**Issue:** `DEFAULT_TVA_RENOVATION_RATE = 0.10` applied with `tva_uncertain=True` but still populates a numeric rate.

**Why it matters:** Downstream may price with 10% TVA while locaux pro / établissement recevant du public may differ.

**Regression test:** `tests/test_weakness_regressions.py::test_commercial_venue_does_not_emit_confident_tva_without_input` — wine bar venue: `tva_category_rate is None`, `tva_uncertain=True`, `confidence < 0.6`.

**Prevention:** Separate `tva_category_rate` from `tva_hypothesis`; pricing gate should require explicit customer declaration for final quote.

## 3. Live vision: drain not visible in photo_02 (observed 2026-05-17)

**Issue:** Anthropic correctly reported no floor drain in `photo_02`, triggering a high-impact conflict with the drawing drain hypothesis — but other photos were not processed (cap=2), so coverage is incomplete.

**Why it matters:** Single-photo negative evidence can over-block pricing if other angles would show the stack access point.

**Regression tests:** `tests/test_weakness_regressions.py::test_vision_drain_quorum_downgrades_when_any_photo_shows_drain` (any `drain_visible=True` → no photo-only must-have drain blocker / no `drainage.visibility` conflict); `test_vision_drain_unanimous_false_keeps_visibility_conflict` (all False → conflict retained).

**Prevention:** Multi-photo quorum before `blocks_pricing=true` on drainage visibility.
