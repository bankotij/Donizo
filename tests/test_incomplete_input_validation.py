"""Incomplete input still yields valid brief with blockers."""

from donizo_scope.fusion import fuse_observations
from donizo_scope.provenance import ModalitySource, Provenance
from donizo_scope.readiness import evaluate_pricing_readiness
from donizo_scope.schema import ScopeBrief, ShowerSpec, SpaceState, TextObservation


def test_incomplete_input_valid_brief_not_pricing_ready():
    minimal_text = TextObservation(
        shower_count=None,
        job_type_label=None,
        provenance=Provenance(
            modality=ModalitySource.TEXT,
            capture_id="incomplete",
            extractor_id="test",
            confidence=0.3,
        ),
    )
    brief = fuse_observations(text=minimal_text)
    brief = ScopeBrief(
        title=brief.title,
        description="Incomplete",
        shower_spec=ShowerSpec(provenance=minimal_text.provenance, confidence=0.3),
        existing_state=SpaceState(
            description="Unknown",
            provenance=minimal_text.provenance,
            confidence=0.3,
        ),
    )
    readiness = evaluate_pricing_readiness(brief)

    assert isinstance(brief, ScopeBrief)
    assert readiness.ready_for_pricing is False
    assert len(readiness.blockers) > 0
    assert any("shower" in b.lower() or "job" in b.lower() for b in readiness.blockers)
