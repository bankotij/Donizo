# AI conversation history

## Assistance disclosure

AI assistance was used during development of this repository (prompting, implementation support, and documentation drafting). Prompts and AI-assisted workflow notes are documented here for transparency.

**Submission owner:** Jay Bankoti — final implementation decisions, validation, test runs, and submission are owned by Jay Bankoti.

No API keys or private credentials are included in this repository.

## Primary prompt (abridged)

User provided the full Donizo Scope Modeling Engineer technical test specification including:

- Repository structure and commit sequence
- Schema, extractor, fusion, readiness, eval, CLI requirements
- Documentation deliverables
- Wine bar shower customer input (French text)
- Facade schema migration requirement

## AI contributions

- Scaffolded Python package layout and Pydantic models
- Implemented deterministic French text parser, two-pass drawing parser, vision provider interfaces, audio scaffold, fusion, readiness gate, eval harness, CLI
- Drafted documentation files in `docs/` (reviewed and edited by submitter)
- Structured git commits per requested messages

## Human / reviewer responsibilities (submitter)

- Assignment input photos and drawing in `data/input/`
- Provider API keys in local `.env` only
- Live multimodal runs and output regeneration
- Validate regulatory citations and on-site measurements before production quotes

## Follow-up prompts (summary)

- Initial build: scaffold through milestone commits per assignment plan
- Live multimodal finalization: Anthropic vision on photos, drawing input, output/eval regeneration
- Submission hardening: task materials, question ranking, versioned fields, weakness regression tests, console screenshot
- Multi-provider vision: PDF-style run across Anthropic, OpenAI, Gemini (Gemini skipped on quota when applicable)
- Final pre-push audit: author wording cleanup, deliverable verification

## Live run notes (no secrets)

- Anthropic and OpenAI vision: real API calls documented in `outputs/scope_brief.json` provenance and `docs/cost_and_routing.md`
- Gemini: routed in multi-provider mode; skipped with logged 429/quota when free tier exhausted
- Screenshot: `docs/screenshots/anthropic-console-usage.png` (review/redact account identifiers before external share)
