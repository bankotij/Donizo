"""CLI for extraction and evaluation."""

from __future__ import annotations

import json
import os
from pathlib import Path

import typer
from dotenv import load_dotenv

from donizo_scope.evals import run_eval, write_eval_results
from donizo_scope.extractors.audio_extractor import AudioExtractor, MockTranscriber
from donizo_scope.extractors.drawing_parser import find_drawing_file, parse_drawing
from donizo_scope.extractors.text_extractor import load_and_extract
from donizo_scope.extractors.vision_extractor import (
    MissingAPIKey,
    VisionExtractor,
    use_multi_provider_mode,
)
from donizo_scope.fusion import fuse_observations
from donizo_scope.readiness import apply_readiness

app = typer.Typer(help="Donizo scope modeling CLI")
load_dotenv()


@app.command("run")
def run_extraction(
    input_dir: Path = typer.Option(..., "--input", help="Input directory (data/input)"),
    output: Path = typer.Option(..., "--output", help="Output scope_brief.json path"),
    demo_audio: bool = typer.Option(
        False,
        "--demo-audio",
        help="Include mock audio transcription",
    ),
) -> None:
    """Run multimodal extraction pipeline."""
    text_path = input_dir / "customer_text_fr.txt"
    if not text_path.exists():
        typer.echo(f"Missing {text_path}", err=True)
        raise typer.Exit(1)

    text_obs = load_and_extract(str(text_path))
    typer.echo("✓ Text extraction complete")

    drawing_obs = None
    drawing_dir = input_dir / "drawing"
    drawing_file = find_drawing_file(drawing_dir)
    drawing_obs = parse_drawing(drawing_file)
    if drawing_file:
        typer.echo(f"✓ Drawing parser (two-pass) — source: {drawing_file.name}")
    else:
        typer.echo("✓ Drawing parser (two-pass) complete (no image file)")

    vision_obs: list = []
    photos_dir = input_dir / "photos"
    max_photos = int(os.environ.get("DONIZO_VISION_MAX_PHOTOS", "2"))
    use_vision = any(
        path.is_file()
        for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp")
        for path in photos_dir.glob(ext)
    )
    if use_vision:
        try:
            multi = use_multi_provider_mode()
            extractor = VisionExtractor(max_photos=max_photos)
            vision_obs = extractor.extract_from_directory(photos_dir)
            for err in extractor.last_provider_errors:
                typer.echo(f"⚠ Vision provider skipped: {err[:200]}", err=True)
            if vision_obs:
                providers_used = sorted(
                    {
                        v.provenance.extractor_id.split(":")[-1]
                        for v in vision_obs
                    }
                )
                photo_ids = sorted({v.photo_id for v in vision_obs})
                if multi and len(providers_used) > 1:
                    mode = "multi"
                elif multi and extractor.last_provider_errors:
                    mode = f"multi (partial — {', '.join(providers_used)} only)"
                else:
                    mode = providers_used[0]
                typer.echo(
                    f"✓ Vision extraction ({mode}): {len(vision_obs)} observation(s) "
                    f"from [{', '.join(providers_used)}] — photos [{', '.join(photo_ids)}]"
                )
            else:
                typer.echo("⚠ Vision returned no observations", err=True)
        except MissingAPIKey as e:
            typer.echo(f"⚠ Vision skipped: {e}", err=True)
        except Exception as e:
            typer.echo(f"⚠ Vision failed: {e}", err=True)
    else:
        typer.echo("⚠ No photos found — vision skipped")

    audio_obs = None
    if demo_audio or os.environ.get("DONIZO_DEMO_AUDIO", "").lower() == "true":
        audio_obs = AudioExtractor(MockTranscriber()).extract("demo.wav")
        typer.echo("✓ Demo audio transcription included")

    brief = fuse_observations(
        text=text_obs,
        drawing=drawing_obs,
        vision=vision_obs,
        audio=audio_obs,
    )
    brief = apply_readiness(brief)

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        brief.model_dump_json(indent=2),
        encoding="utf-8",
    )
    typer.echo(f"Wrote {output}")
    if brief.pricing_readiness:
        typer.echo(
            f"Pricing ready: {brief.pricing_readiness.ready_for_pricing} "
            f"(preliminary: {brief.pricing_readiness.ready_for_preliminary_pricing})"
        )


@app.command("eval")
def run_evaluation(
    scope: Path = typer.Option(..., "--scope"),
    ground_truth: Path = typer.Option(..., "--ground-truth"),
    output: Path = typer.Option(..., "--output"),
) -> None:
    """Evaluate scope brief against ground truth."""
    result = run_eval(scope, ground_truth)
    write_eval_results(result, output)
    typer.echo(f"Pass rate: {result['summary']['pass_rate']:.0%} ({result['summary']['passed']}/{result['summary']['total']})")
    if result["failed_assertions"]:
        typer.echo(f"Failed: {', '.join(result['failed_assertions'])}")


@app.command("report")
def export_report(
    scope: Path = typer.Option(..., "--scope", help="Validated scope brief JSON"),
    output: Path = typer.Option(..., "--output", help="Standalone HTML report"),
) -> None:
    """Export a printable review with evidence and unresolved pricing questions."""
    from donizo_scope.schema import ScopeBrief
    from donizo_scope.report import render_report
    brief = ScopeBrief.model_validate_json(scope.read_text(encoding="utf-8"))
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_report(brief), encoding="utf-8")
    typer.echo(f"Wrote {output}")


if __name__ == "__main__":
    app()
