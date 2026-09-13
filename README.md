# Donizo Scope Modeling

Production-minded **multimodal scope extraction** for French renovation jobs: customer text, hand drawings, site photos, and (future) audio → typed **`ScopeBrief`** JSON with provenance, confidence, conflicts, and a pricing-readiness gate for downstream quoting.

## Architecture

```
data/input/          CLI (run)           outputs/
  customer_text_fr     │              scope_brief.json
  drawing/             ├─ text_extractor ─┐
  photos/              ├─ drawing_parser ─┼─ fusion ── readiness ──►
  (audio)              ├─ vision_*      ─┘
                       └─ audio (demo)
                              │
                         evals ◄── ground_truth.json
```

| Module | Role |
|--------|------|
| `schema.py` | Pydantic contract: tasks, materials, provenance, facade scope |
| `extractors/text_extractor.py` | Deterministic French rules (no API key) |
| `extractors/drawing_parser.py` | Two-pass geometry → semantics |
| `extractors/vision_extractor.py` | Anthropic / OpenAI / Gemini (optional) |
| `extractors/audio_extractor.py` | Transcriber-injectable scaffold |
| `fusion.py` | Cross-modal merge, conflict preservation |
| `readiness.py` | Explicit pricing criteria + blockers |
| `evals.py` | Ground-truth assertion harness |

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # optional: vision keys
```

Optional vision providers:

```bash
pip install -e ".[providers]"
```

## Environment variables

| Variable | Purpose |
|----------|---------|
| `ANTHROPIC_API_KEY` | Claude vision |
| `OPENAI_API_KEY` | GPT-4o vision |
| `GOOGLE_API_KEY` | Gemini vision |
| `OPENAI_VISION_MODEL` | Default `gpt-4o` |
| `ANTHROPIC_VISION_MODEL` | Default `claude-sonnet-4-6` (auto-fallback if env model 404) |
| `GEMINI_VISION_MODEL` | Default `gemini-2.0-flash` |
| `DONIZO_DEMO_AUDIO` | `true` to include mock voice note |
| `DONIZO_VISION_MAX_PHOTOS` | Max photos per run (default 2) |
| `DONIZO_VISION_MULTI_PROVIDER` | `true` (default): run **every** provider that has a key on each photo |
| `DONIZO_VISION_PROVIDER` | Force one provider (`anthropic` / `openai` / `gemini`); disables multi |

**Without keys:** text + drawing fusion runs; vision skipped with warning.

## Commands

```bash
pytest

python -m donizo_scope.cli run \
  --input data/input \
  --output outputs/scope_brief.json

python -m donizo_scope.cli eval \
  --scope outputs/scope_brief.json \
  --ground-truth data/ground_truth.json \
  --output outputs/eval_results.json
```

Demo audio:

```bash
DONIZO_DEMO_AUDIO=true python -m donizo_scope.cli run --input data/input --output outputs/scope_brief.json
```

## Printable scope review

Turn a scope brief into a portable review for the estimator. The report puts blocking questions first, shows the source attached to each task and recomputes the readiness criteria from the supplied brief. It loads no scripts or external resources.

```bash
python -m donizo_scope.cli report --scope outputs/scope_brief.json --output outputs/scope-review.html
```

Open the HTML locally or print it to PDF. Text from the input is escaped before rendering.

## Versioned fields

`ScopeBrief` includes parallel versioned mirrors for mutable contract fields:

- `title_v`, `description_v`, `existing_state_v`, `target_state_v` — each a `VersionedField` with `current`, `version`, `provenance`, `history[]`
- Flat `title`, `description`, `existing_state`, `target_state` remain for downstream compatibility

## Known limitations

- Drawing parser uses honest assignment fallbacks when OCR/image not provided
- TVA 10% flagged uncertain for commercial wine bar
- Material quantities not computed without site dimensions
- Vision requires photos in `data/input/photos/` and provider keys

## Submission checklist

- [x] Git repo with milestone commits (see `git log`)
- [x] Pydantic schema with provenance + readiness
- [x] Deterministic French text extractor
- [x] Two-pass drawing parser
- [x] Vision provider interfaces (real SDK calls)
- [x] Audio scaffold with injectable transcriber
- [x] Fusion + pricing readiness
- [x] Eval harness + ground truth (12 assertions)
- [x] pytest (8 tests)
- [x] `outputs/scope_brief.json` + `eval_results.json`
- [x] Docs in `docs/` including `MIGRATION.md`
- [ ] Copy assignment photos/drawing into `data/input/` (reviewer)
- [ ] Run vision with your API keys locally (optional)

## Documentation

Assignment docs in `docs/`:

`predictions.md`, `weaknesses.md`, `MIGRATION.md`, `reasoning_trace.md`, `tradeoff_sliders.md`, `regulatory_citations.md`, `adversarial_cases.md`, `failure_modes.md`, `cost_and_routing.md`, `code_ownership.md`, `hire_2.md`, `rollout.md`, `whats_missing.md`, `ai_conversation_history.md`
