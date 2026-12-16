# Donizo

Donizo turns French renovation requests, drawings and optional site photos into a brief an estimator can review. Each item keeps a link to its source. When two inputs disagree, the brief records the conflict so the estimator can follow up.

[Read the sample brief](./outputs/scope_brief.json) · [Check the 12 evaluation results](./outputs/eval_results.json) · [Inspect the pricing rules](./src/donizo_scope/readiness.py)

## Why the sample needs a site check

The customer wants two showers. The notes mention a 100 mm drain connection, but a site photo shows no visible floor drain. The estimator can prepare a preliminary estimate. A final quote still depends on confirming the connection point and how to access it.

The sample passes all 12 extraction checks. Two questions still block pricing. The [fusion step](./src/donizo_scope/fusion.py) keeps the evidence for both so the next person can see why the job is on hold.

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
# Optional for vision providers only: copy .env.example to .env and add your keys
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

Without provider keys, the CLI combines text and drawing inputs and skips vision.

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

- The drawing parser falls back to sample assumptions when OCR or an image is missing.
- The sample flags the applicable VAT rate for review.
- Material quantities not computed without site dimensions
- Vision requires photos in `data/input/photos/` and provider keys

## Further reading

- [Failure modes](./docs/failure_modes.md) and [adversarial cases](./docs/adversarial_cases.md)
- [Schema migration](./docs/MIGRATION.md) and [cost routing](./docs/cost_and_routing.md)
- [Design notes](./docs/) and [original project brief](./Donizo_Scope_Modeling_Engineer_Test.pdf)
