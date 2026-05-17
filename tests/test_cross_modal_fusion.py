"""Cross-modal fusion conflict preservation."""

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


def test_drawing_photo_disagreement_preserves_conflict():
    text = extract_french_text(CUSTOMER_TEXT)
    drawing = parse_drawing()
    vision = [fixture_vision_observation("photo_01")]

    brief = fuse_observations(text=text, drawing=drawing, vision=vision)

    assert len(brief.extraction_metadata.conflicts) >= 1
    conflict_paths = [c.field_path for c in brief.extraction_metadata.conflicts]
    assert any("drain" in p for p in conflict_paths)

    drain_questions = [
        q
        for q in brief.clarifying_questions
        if "drain" in q.question.lower() or "évacuation" in q.question.lower()
    ]
    assert len(drain_questions) >= 1
    assert any(q.severity == GapSeverity.MUST_HAVE for q in drain_questions)
    assert brief.clarifying_questions[0].severity == GapSeverity.MUST_HAVE


def test_text_retained_when_conflict():
    text = extract_french_text(CUSTOMER_TEXT)
    drawing = parse_drawing(known_facts={"dimensions": [{"label": "partition_wall_height_m", "value": 2.5, "unit": "m", "confidence": 0.5}]})
    brief = fuse_observations(text=text, drawing=drawing)
    assert brief.partition_wall.height_m == 2.0
