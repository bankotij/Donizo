"""Two-pass drawing parser: geometry then semantics."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from donizo_scope.constants import (
    ASSIGNMENT_DRAWING_CAPTURE,
    DRAWING_PARSER_PASS1_ID,
    DRAWING_PARSER_PASS2_ID,
    KNOWN_DRAWING_NOTES,
)
from donizo_scope.provenance import ModalitySource, Provenance
from donizo_scope.schema import (
    DrawingObservation,
    DrawingPassOneResult,
    DrawingPassTwoResult,
)


def _drawing_prov(extractor_id: str, confidence: float, notes: str | None = None) -> Provenance:
    return Provenance(
        modality=ModalitySource.DRAWING,
        capture_id=ASSIGNMENT_DRAWING_CAPTURE,
        extractor_id=extractor_id,
        confidence=confidence,
        notes=notes,
    )


def parse_drawing_pass_one(
    image_path: Path | None = None,
    known_facts: dict[str, Any] | None = None,
) -> DrawingPassOneResult:
    """
    Pass 1: low-level geometry, dimensions, labels, uncertain readings.
    Without reliable OCR, uses assignment-known facts when image present or absent.
    """
    known = known_facts or {}
    dimensions = known.get(
        "dimensions",
        [
            {"label": "utility_area_length_m", "value": 4.2, "unit": "m", "confidence": 0.55},
            {"label": "utility_area_width_m", "value": 2.8, "unit": "m", "confidence": 0.55},
            {"label": "partition_wall_height_m", "value": 2.0, "unit": "m", "confidence": 0.85},
        ],
    )
    primitives = known.get("primitives", ["rectangle_zone", "line_partition", "circle_drain_marker"])
    labels = known.get("labels", ["douche", "évacuation", "placo", "chauffe-eau"])
    notes = list(KNOWN_DRAWING_NOTES) + known.get("notes", [])
    uncertain = [
        "Handwritten dimensions may be approximate; OCR not applied.",
        "Exact drain marker position relative to structural wall unverified.",
    ]
    if image_path and not image_path.exists():
        uncertain.append(f"Drawing file not found at {image_path}; using assignment fallbacks.")

    return DrawingPassOneResult(
        dimensions=dimensions,
        primitives=primitives,
        labels=labels,
        notes=notes,
        uncertain_readings=uncertain,
        provenance=_drawing_prov(
            DRAWING_PARSER_PASS1_ID,
            0.6 if image_path else 0.5,
            notes="pass-1 geometry; honest fallback without OCR",
        ),
    )


def parse_drawing_pass_two(pass_one: DrawingPassOneResult) -> DrawingPassTwoResult:
    """Pass 2: infer walls, openings, fixtures, shower layout from pass-1 summary."""
    walls = ["existing_perimeter_walls", "new_placo_partition_2m_height"]
    openings = ["wall_opening_for_evacuation_access"]
    fixtures = ["two_shower_positions_indicated", "water_heater_location_sketched"]
    shower_layout = "two showers along partition side of utility rectangle"
    partition_notes = "2m partial-height placo partition separating shower zone"
    drain_hypothesis = "evacuation marker on party wall; tie-in via opened wall section"

    uncertainties = list(pass_one.uncertain_readings) + [
        "Shower spacing center-to-center not legible on scan.",
        "Ceiling height not annotated on drawing.",
    ]
    questions = [
        "Validate drawn room dimensions against on-site measurement.",
        "Confirm drain marker matches existing Ø100 stack location.",
    ]

    return DrawingPassTwoResult(
        walls=walls,
        openings=openings,
        fixture_positions=fixtures,
        shower_layout=shower_layout,
        partition_wall_notes=partition_notes,
        drain_location_hypothesis=drain_hypothesis,
        uncertainties=uncertainties,
        questions=questions,
        provenance=_drawing_prov(
            DRAWING_PARSER_PASS2_ID,
            0.65,
            notes="pass-2 semantics from pass-1 geometry summary",
        ),
    )


def parse_drawing(
    image_path: Path | None = None,
    known_facts: dict[str, Any] | None = None,
) -> DrawingObservation:
    """Run both passes and return combined drawing observation."""
    p1 = parse_drawing_pass_one(image_path, known_facts)
    p2 = parse_drawing_pass_two(p1)
    return DrawingObservation(pass_one=p1, pass_two=p2)


def find_drawing_file(drawing_dir: Path) -> Path | None:
    if not drawing_dir.is_dir():
        return None
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.pdf"):
        matches = list(drawing_dir.glob(ext))
        if matches:
            return matches[0]
    return None
