"""Executable regression tests for weaknesses documented in docs/weaknesses.md."""

from donizo_scope.extractors.drawing_parser import parse_drawing
from donizo_scope.extractors.text_extractor import extract_french_text
from donizo_scope.extractors.vision_extractor import fixture_vision_observation
from donizo_scope.fusion import fuse_observations
from donizo_scope.provenance import GapSeverity

CUSTOMER_TEXT = """
Création de 2 douches vestiaires monter un mur en placo de 2 mètres de haut
(pas pleine hauteur)
Ouverture mur pour aller récupérer évacuation 100
Installation chauffe eau et raccordement
"""


def test_drawing_fallback_must_not_override_text_height():
    """Weakness #1: wrong drawing fallback must not override customer text height."""
    text = extract_french_text(CUSTOMER_TEXT)
    drawing = parse_drawing(
        known_facts={
            "dimensions": [
                {"label": "partition_wall_height_m", "value": 4.0, "unit": "m", "confidence": 0.55}
            ]
        }
    )
    brief = fuse_observations(text=text, drawing=drawing)

    assert brief.partition_wall.height_m == 2.0
    conflict_paths = [c.field_path for c in brief.extraction_metadata.conflicts]
    assert "partition_wall.height_m" in conflict_paths


def test_commercial_venue_does_not_emit_confident_tva_without_input():
    """Weakness #2: wine bar must not get a confident numeric TVA rate without customer input."""
    text = extract_french_text(CUSTOMER_TEXT)
    brief = fuse_observations(text=text)

    assert brief.site is not None
    assert "bar" in (brief.site.venue_type or "").lower()
    assert brief.regulatory_context is not None
    assert brief.regulatory_context.tva_uncertain is True
    assert brief.regulatory_context.confidence < 0.6
    assert brief.regulatory_context.tva_category_rate is None


def test_vision_drain_quorum_downgrades_when_any_photo_shows_drain():
    """Weakness #3: one photo showing drain downgrades photo-only must-have blockers."""
    text = extract_french_text(CUSTOMER_TEXT)
    drawing = parse_drawing()
    vision = [
        fixture_vision_observation("photo_01", drain_visible=False),
        fixture_vision_observation("photo_02", drain_visible=False),
        fixture_vision_observation("photo_03", drain_visible=True),
    ]
    brief = fuse_observations(text=text, drawing=drawing, vision=vision)

    photo_no_drain_must = [
        q
        for q in brief.clarifying_questions
        if q.severity == GapSeverity.MUST_HAVE and "no visible floor drain" in q.question.lower()
    ]
    assert photo_no_drain_must == []
    assert not any(c.field_path == "drainage.visibility" for c in brief.extraction_metadata.conflicts)


def test_vision_drain_unanimous_false_keeps_visibility_conflict():
    """Weakness #3 baseline: unanimous no-drain photos keep drawing vs photo conflict."""
    text = extract_french_text(CUSTOMER_TEXT)
    drawing = parse_drawing()
    vision = [
        fixture_vision_observation("photo_01", drain_visible=False),
        fixture_vision_observation("photo_02", drain_visible=False),
    ]
    brief = fuse_observations(text=text, drawing=drawing, vision=vision)

    assert any(c.field_path == "drainage.visibility" for c in brief.extraction_metadata.conflicts)
    assert any("no visible floor drain" in q.question.lower() for q in brief.clarifying_questions)
