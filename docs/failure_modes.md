# Failure modes

| Failure mode | Detection | Mitigation | Cost of mitigation |
|--------------|-----------|------------|-------------------|
| Anthropic 429 / outage | HTTP status, retry budget, provider health flag | Fail over to Gemini/OpenAI; text+drawing-only degraded mode | +€0.15–0.40/job (alternate model) |
| Vision misclassifies fixture | Low inter-model agreement; confidence < 0.6 | Second provider vote; human photo review queue | +€0.20 + 5 min human |
| Schema evolution failure | Pydantic validation on CI; migration tests | Versioned `schema_version`; dual-read period | Engineering time (fixed) |
| OCR/drawing dimension mistake | Conflict vs text; confidence on measurement | Block pricing; must-have site measure question | Site visit (~€80–150) |
| French ambiguity ("évacuation 100") | Regex + LLM disagreement | Clarifying question; never silent parse | +1 question latency |
| Missing drain information | `drain_visible=false` + no diameter | Must-have blocker; readiness false | Site visit or additional photos |
| Audio transcriber hallucination | Compare audio-derived vs text conflicts | Text modality wins; lower audio confidence | Negligible |
