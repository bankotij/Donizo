"""Submission hardening: task materials, question ranking, versioned fields."""

from donizo_scope.extractors.text_extractor import extract_french_text
from donizo_scope.fusion import fuse_observations
from donizo_scope.provenance import GapSeverity

CUSTOMER_TEXT = """
Création de 2 douches vestiaires monter un mur en placo de 2 mètres de haut
(pas pleine hauteur)
Ouverture mur pour aller récupérer évacuation 100
Installation chauffe eau et raccordement
"""


def test_tasks_have_materials():
    text = extract_french_text(CUSTOMER_TEXT)
    brief = fuse_observations(text=text)
    by_id = {t.task_id: t for t in brief.tasks}
    assert len(by_id["task_partition"].materials) >= 3
    assert len(by_id["task_showers"].materials) >= 3
    assert len(by_id["task_drain"].materials) >= 1
    assert any("placo" in m.name.lower() or "plaster" in m.name.lower() for m in by_id["task_partition"].materials)


def test_must_have_drainage_question_ranked_first():
    text = extract_french_text(CUSTOMER_TEXT)
    brief = fuse_observations(text=text)
    assert brief.clarifying_questions
    first = brief.clarifying_questions[0]
    assert first.severity == GapSeverity.MUST_HAVE
    assert first.blocks_pricing is True
    assert first.rank == 1
    assert "ø100" in first.question.lower() or "évacuation" in first.question.lower()
    ignore_qs = [q for q in brief.clarifying_questions if q.severity == GapSeverity.IGNORE]
    assert ignore_qs
    assert ignore_qs[-1].severity == GapSeverity.IGNORE


def test_versioned_fields_on_brief():
    text = extract_french_text(CUSTOMER_TEXT)
    brief = fuse_observations(text=text)
    assert brief.title_v is not None
    assert brief.title_v.current == brief.title
    assert brief.title_v.version == 1
    assert brief.title_v.provenance is not None
    assert brief.title_v.history == []
    assert brief.description_v is not None
    assert brief.existing_state_v is not None
    assert brief.target_state_v is not None
