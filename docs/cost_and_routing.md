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

## Screenshots

_Placeholder: Anthropic console usage screenshot — redact API keys._

_Placeholder: OpenAI usage dashboard — redact org tokens._

_Placeholder: Google AI Studio Gemini billing — redact project ID._

## Anthropic down 4h (peak) — degraded mode

1. Route vision to Gemini then OpenAI only; skip Anthropic until health green.
2. Run text + drawing fusion always; max 1 photo in degraded mode.
3. **Hard cost ceiling:** €0.60/job (degraded); no multi-model vote.
4. Set `ready_for_preliminary_pricing=true` with vision blockers listed; final pricing blocked until provider diversity restored or human QS.
