# Eval predictions vs actual

Predictions recorded **before** first eval run on deterministic text + drawing fusion (no vision API).

| Field type | Predicted precision | Predicted recall | Actual precision | Actual recall | Delta | Notes |
|------------|--------------------:|-----------------:|-----------------:|--------------:|------:|-------|
| quantity | 0.98 | 0.98 | 1.00 | 1.00 | +0.02 | Regex on "2 douches" is reliable |
| measurement | 0.90 | 0.85 | 1.00 | 1.00 | +0.10/+0.15 | Height 2m from text; drawing agrees |
| plumbing | 0.88 | 0.90 | 1.00 | 1.00 | +0.12/+0.10 | Ø100 + chauffe-eau from text |
| classification | 0.92 | 0.90 | 1.00 | 1.00 | +0.08/+0.10 | "vestiaires" keyword |
| structural | 0.85 | 0.85 | 1.00 | 1.00 | +0.15 | Wall opening phrase match |
| materials | 0.75 | 0.70 | 1.00 | 1.00 | +0.25/+0.30 | Placo named; qty still unknown |
| questions | 0.80 | 0.85 | 1.00 | 1.00 | +0.20/+0.15 | Drainage Q always emitted |
| regulatory | 0.50 | 0.60 | 1.00 | 1.00 | +0.50/+0.40 | TVA flagged uncertain (passes `tva_or_uncertain`) |
| target_state | 0.85 | 0.80 | 1.00 | 1.00 | +0.15/+0.20 | Template target string |
| vision (not in GT) | 0.55 | 0.40 | n/a | n/a | — | No photos in repo during eval |

**Summary (pre-vision):** 12/12 assertions passed (100%). Deterministic text path exceeded predictions; vision/drawing ambiguity not exercised without photos.

## Live multimodal run (after Anthropic vision + `floor_plan.png`)

| Field type | Actual precision | Actual recall | Notes |
|------------|-----------------:|--------------:|-------|
| All GT field types | 1.00 | 1.00 | 12/12 assertions still pass |
| vision-derived site context | n/a | n/a | Rich stone-wall observations in `existing_state`; not in GT |

**Post-live summary:** 12/12 assertions passed (100%). Vision added real photo provenance (`vision_multimodal_v1:anthropic`) and a `drainage.visibility` conflict (drawing hypothesis vs photo_02 no visible drain). Final pricing correctly blocked.

> **Caveat:** The eval is intentionally narrow and job-specific. It validates this extraction path for the Donizo wine-bar shower case, but it does not prove general renovation understanding. The next useful eval set would include 20–50 varied renovation jobs with contractor-labeled scope fields.

**Where vision/drawing still hurt:** floor area quantities (drawing still fallback dims), drain exact location (photo_02: no visible drain), material quantities — human QS still required.

**Post-hardening (materials + ranking + versioned fields):** Eval remains 12/12 on deterministic path; live multimodal output includes task-level materials and `title_v`/`description_v`/state versioned mirrors.

> **Caveat (repeated):** The eval is intentionally narrow and job-specific. It validates this extraction path for the Donizo wine-bar shower case, but it does not prove general renovation understanding. The next useful eval set would include 20–50 varied renovation jobs with contractor-labeled scope fields.
