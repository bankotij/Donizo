"""Facade (ravalement) scope builder — schema v0.2."""

from __future__ import annotations

from donizo_scope.constants import FUSION_ENGINE_ID
from donizo_scope.fusion_utils import attach_versioned_fields, rank_clarifying_questions
from donizo_scope.provenance import GapSeverity, ModalitySource, Provenance
from donizo_scope.readiness import apply_readiness
from donizo_scope.schema import (
    ClarifyingQuestion,
    ExtractionMetadata,
    FacadeScope,
    JobCategory,
    RegulatoryContext,
    ScopeBrief,
    SpaceState,
    Task,
    TaskType,
)


def build_facade_scope_brief(
    surface_description: str = "Street-facing Haussmannian limestone facade — full elevation",
    scaffolding: bool = True,
    protected_zone: bool = True,
) -> ScopeBrief:
    """Build ravalement de façade scope (no interior rooms)."""
    prov = Provenance(
        modality=ModalitySource.TEXT,
        capture_id="facade_customer_brief",
        extractor_id="facade_template_v1",
        confidence=0.85,
    )
    facade = FacadeScope(
        street_facing=True,
        surface_description=surface_description,
        scaffolding_required=scaffolding,
        haussmannian=True,
        protected_zone=protected_zone,
        declaration_prealable=True,
        batiments_de_france=protected_zone,
        copropriete_authorization=True,
        room_count=0,
        provenance=prov,
        confidence=0.85,
    )
    regulatory = RegulatoryContext(
        tva_category_rate=0.10,
        tva_category_label="TVA travaux rénovation (façade — à valider)",
        tva_uncertain=True,
        permits_required=[
            "déclaration préalable en mairie",
            "avis ABF si secteur protégé",
            "autorisation copropriété",
        ],
        protected_zone_notes="Secteur sauvegardé / Bâtiments de France possible",
        copropriete_authorization_required=True,
        provenance=prov,
        confidence=0.8,
    )
    tasks = [
        Task(
            task_id="facade_scaffold",
            task_type=TaskType.SCAFFOLDING,
            description="Install façade scaffolding and safety access",
            point_a_initial_state="No scaffolding",
            point_b_final_state="Compliant scaffold covering street-facing elevation",
            provenance=prov,
            confidence=0.9,
            pricing_impact="high",
        ),
        Task(
            task_id="facade_ravalement",
            task_type=TaskType.FACADE_REPAIR,
            description="Ravalement: repairs, cleaning, coating per DTU façade specs",
            point_a_initial_state="Weathered Haussmannian facade",
            point_b_final_state="Restored compliant street-facing envelope",
            provenance=prov,
            confidence=0.85,
            dependencies=["facade_scaffold"],
            pricing_impact="high",
        ),
    ]
    questions = [
        ClarifyingQuestion(
            question_id="facade_abf",
            question="Confirm ABF (Architectes des Bâtiments de France) filing requirement for this address.",
            severity=GapSeverity.MUST_HAVE,
            related_field_paths=["facade_scope.batiments_de_france"],
            provenance=prov,
            blocks_pricing=True,
        ),
        ClarifyingQuestion(
            question_id="facade_copro",
            question="Obtain copropriété AGM authorization — date and conditions?",
            severity=GapSeverity.MUST_HAVE,
            related_field_paths=["facade_scope.copropriete_authorization"],
            provenance=prov,
            blocks_pricing=True,
        ),
    ]
    brief = ScopeBrief(
        title="Ravalement de façade — immeuble haussmannien Paris",
        description="Full street-facing facade restoration with scaffolding and regulatory filings",
        job_category=JobCategory.FACADE_RENOVATION,
        site=None,
        existing_state=SpaceState(
            description="Degraded 19th-century limestone facade with localised microcracks",
            provenance=prov,
            confidence=0.8,
        ),
        target_state=SpaceState(
            description="Restored, compliant street-facing facade ready for inspection",
            provenance=prov,
            confidence=0.85,
        ),
        shower_spec=None,
        facade_scope=facade,
        tasks=tasks,
        clarifying_questions=rank_clarifying_questions(questions),
        regulatory_context=regulatory,
        extraction_metadata=ExtractionMetadata(
            schema_version="0.2.0",
            fusion_engine_id=FUSION_ENGINE_ID,
            modalities_present=["text"],
            extractors_used=["facade_template_v1"],
        ),
    )
    return apply_readiness(attach_versioned_fields(brief, prov))
