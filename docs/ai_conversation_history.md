# AI conversation history

## Assistance disclosure

This repository was built with **Cursor AI agent assistance** (Claude), openly disclosed per assignment rules. No API keys or private credentials are included.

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
- Authored documentation files in `docs/`
- Structured git commits per requested messages

## Human / reviewer responsibilities

- Copy assignment photos and drawing into `data/input/`
- Add provider API keys to local `.env` for live vision runs
- Validate regulatory citations and on-site measurements before production quotes

## Follow-up prompts

- "Begin now with Step 1 and Step 2" — initialized git and implementation plan execution
