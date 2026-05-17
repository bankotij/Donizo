# Rollout plan

## Week 1
- Deterministic text + drawing fusion in production shadow mode
- `ScopeBrief` JSON to pricing team Slack/webhook
- Eval harness on 10 historical jobs
- Readiness gate blocks auto-quote when must-have unanswered

## Week 4
- Vision on 2 photos / job with provider failover
- Human review queue for conflicts with `pricing_impact=high`
- Dashboard: pass rate, blocker frequency, cost/job

## 90-day feature flags
- Audio transcription (faster-whisper)
- Multi-model vision vote
- Auto-TVA classification

## Kill if metrics flat
- Third vision provider — kill if +2% assertion pass for +40% cost
- LLM text enhancement — kill if rules-only within 5% on eval set
- Drawing VLM pass — kill if OCR+rules beats VLM on dimension MAPE
