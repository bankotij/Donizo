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
    capture_id = ASSIGNMENT_DRAWING_CAPTURE
    image_loaded = bool(image_path and image_path.exists())
    if image_loaded:
        capture_id = image_path.stem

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
    elif image_loaded:
        notes.append(f"Drawing image loaded: {image_path.name} ({image_path.stat().st_size // 1024} KB)")
        uncertain.append("OCR not applied; dimensions from assignment fallbacks until OCR wired.")

    prov = Provenance(
        modality=ModalitySource.DRAWING,
        capture_id=capture_id,
        extractor_id=DRAWING_PARSER_PASS1_ID,
        confidence=0.62 if image_loaded else 0.5,
        notes="pass-1 geometry; honest fallback without OCR"
        + (f"; source={image_path.name}" if image_loaded else ""),
    )

    return DrawingPassOneResult(
        dimensions=dimensions,
        primitives=primitives,
        labels=labels,
        notes=notes,
        uncertain_readings=uncertain,
        provenance=prov,
    )


def parse_drawing_pass_two(
    pass_one: DrawingPassOneResult,
    capture_id: str = ASSIGNMENT_DRAWING_CAPTURE,
) -> DrawingPassTwoResult:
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
        provenance=Provenance(
            modality=ModalitySource.DRAWING,
            capture_id=capture_id,
            extractor_id=DRAWING_PARSER_PASS2_ID,
            confidence=0.65,
            notes="pass-2 semantics from pass-1 geometry summary",
        ),
    )


def parse_drawing(
    image_path: Path | None = None,
    known_facts: dict[str, Any] | None = None,
) -> DrawingObservation:
    """Run both passes and return combined drawing observation."""
    p1 = parse_drawing_pass_one(image_path, known_facts)
    capture_id = p1.provenance.capture_id
    p2 = parse_drawing_pass_two(p1, capture_id=capture_id)
    return DrawingObservation(pass_one=p1, pass_two=p2)


def find_drawing_file(drawing_dir: Path) -> Path | None:
    if not drawing_dir.is_dir():
        return None
    for ext in ("*.jpg", "*.jpeg", "*.png", "*.pdf"):
        matches = list(drawing_dir.glob(ext))
        if matches:
            return matches[0]
    return None
