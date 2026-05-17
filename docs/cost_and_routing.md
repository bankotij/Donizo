# Cost and routing

## Per-modality routing

| Modality | Model (routine) | €/call (est.) | Edge trigger | % split (routine) |
|----------|-----------------|--------------:|--------------|------------------:|
| Text | Rules (`french_rules_v1`) | 0.00 | Always | 100% text path |
| Drawing | Pass-1/2 local + optional VLM | 0.05 | Illegible scan | 80% local / 20% VLM |
| Photo | Gemini 2.0 Flash | 0.08 | Low confidence | 60% |
| Photo | Claude Sonnet vision | 0.25 | Gemini fail / high stakes | 30% |
| Photo | GPT-4o vision | 0.20 | Anthropic+Gemini down | 10% |
| Audio | faster-whisper (future) | 0.02 | Voice note present | 0% today (mock) |

**Routine job total:** ~€0.35–0.55 (2 photos + drawing local + text).

**Edge job total:** ~€1.20–1.80 (3-model vision vote + drawing VLM).

## Live run (2026-05-17)

| Item | Value |
|------|--------|
| Provider used | **Anthropic** (`claude-sonnet-4-6` after fallback from deprecated env model id) |
| Photos processed | **2** (`photo_01.png`, `photo_02.png`) via `DONIZO_VISION_MAX_PHOTOS=2` |
| Multi-provider mode | `DONIZO_VISION_MULTI_PROVIDER=true` — each photo × each keyed provider |
| OpenAI | Live run: 2 photos × GPT-4o vision (`vision_multimodal_v1:openai` in scope brief) |
| Gemini | Routed in multi mode; **skipped** on live run with 429 free-tier quota (logged, not faked) |
| Drawing | `data/input/drawing/floor_plan.png` loaded (pass-1/2; OCR not wired) |
| Est. cost per Anthropic vision call | ~€0.02–0.04 (2–3k input tokens + image; Sonnet-tier) |
| **Routine (2 photos, 1 provider)** | ~€0.04–0.08 total vision |
| **Multi (2 photos × 2 providers)** | ~€0.08–0.16 total vision |
| Latency | ~53s for 2 photos (sequential API calls) |
| Outcome | `ready_for_pricing=false`, `ready_for_preliminary_pricing=true`; must-have blocker on drainage visibility (photo_02: no floor drain visible) |

**Run notes:** Initial `ANTHROPIC_VISION_MODEL=claude-sonnet-4-20250514` returned 404; provider now falls back to `claude-sonnet-4-6`. Update local `.env` to match `.env.example` default.

## Console screenshots

Anthropic vision calls for this assignment (review/redact account identifiers before external share):

![Anthropic console — vision usage for Donizo extraction run](screenshots/anthropic-console-usage.png)

See also: `docs/screenshots/anthropic-console-usage.png` and `docs/screenshots/README.md`.

Corroborating evidence in repo:

- `outputs/scope_brief.json` — `vision_multimodal_v1:anthropic` on photo provenance
- CLI stdout — `Vision extraction (anthropic): N photo(s) [photo_01, …]`
- Live-run table above (~€0.02–0.04 per vision call × 2 photos in routine mode)

_OpenAI / Gemini dashboards: not used in live run (keys not set). Add screenshots under `docs/screenshots/` if you run those providers._

## Anthropic down 4h (peak) — degraded mode

1. Route vision to Gemini then OpenAI only; skip Anthropic until health green.
2. Run text + drawing fusion always; max 1 photo in degraded mode.
3. **Hard cost ceiling:** €0.60/job (degraded); no multi-model vote.
4. Set `ready_for_preliminary_pricing=true` with vision blockers listed; final pricing blocked until provider diversity restored or human QS.
