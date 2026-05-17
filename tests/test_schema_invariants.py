"""Schema invariant tests."""

import pytest
from pydantic import ValidationError

from donizo_scope.provenance import ModalitySource, Provenance
from donizo_scope.provenance import GapSeverity
from donizo_scope.schema import (
    ClarifyingQuestion,
    PricingReadiness,
    ScopeBrief,
    ShowerSpec,
    SpaceState,
    VersionedField,
)


def _prov(conf: float = 0.9) -> Provenance:
    return Provenance(
        modality=ModalitySource.TEXT,
        capture_id="test",
        extractor_id="test",
        confidence=conf,
    )


def test_confidence_validation():
    with pytest.raises(ValidationError):
        Provenance(
            modality=ModalitySource.TEXT,
            capture_id="x",
            extractor_id="x",
            confidence=1.5,
        )


def test_versioned_field_requires_provenance():
    vf = VersionedField(current="value", provenance=_prov())
    assert vf.version == 1
    assert vf.current == "value"


def test_partial_scope_brief_valid():
    brief = ScopeBrief(
        title="Partial job",
        description="Incomplete extraction test",
        shower_spec=ShowerSpec(shower_count=1, provenance=_prov(0.6), confidence=0.6),
        existing_state=SpaceState(
            description="unknown",
            provenance=_prov(0.4),
            confidence=0.4,
        ),
        pricing_readiness=PricingReadiness(
            ready_for_pricing=False,
            blockers=["missing drain info"],
        ),
    )
    assert brief.title == "Partial job"
    assert brief.pricing_readiness.ready_for_pricing is False


def test_must_have_question_blocks_pricing():
    q = ClarifyingQuestion(
        question_id="q1",
        question="Where is the drain?",
        severity=GapSeverity.MUST_HAVE,
        provenance=_prov(),
    )
    assert q.blocks_pricing is True
