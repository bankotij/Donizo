"""Fusion helpers: question ranking, materials, versioned fields."""

from __future__ import annotations

from typing import TypeVar

from donizo_scope.provenance import GapSeverity, Provenance
from donizo_scope.schema import (
    ClarifyingQuestion,
    MaterialEstimate,
    ScopeBrief,
    VersionedField,
)

T = TypeVar("T")


def versioned_field(current: T, provenance: Provenance) -> VersionedField[T]:
    return VersionedField(
        current=current,
        version=1,
        provenance=provenance,
        history=[],
        previous_values=[],
    )


def rank_clarifying_questions(questions: list[ClarifyingQuestion]) -> list[ClarifyingQuestion]:
    """Sort: must_have → blocking → drainage/high impact → stable id."""

    def sort_key(q: ClarifyingQuestion) -> tuple:
        severity_rank = {
            GapSeverity.MUST_HAVE: 0,
            GapSeverity.NICE_TO_HAVE: 1,
            GapSeverity.IGNORE: 2,
        }
        blocks_rank = 0 if q.blocks_pricing else 1
        impact_rank = {"high": 0, "medium": 1, "low": 2}.get(q.pricing_impact, 2)
        drainage_priority = 0 if _is_primary_drainage_question(q) else 1
        return (
            severity_rank[q.severity],
            blocks_rank,
            drainage_priority,
            impact_rank,
            q.question_id,
        )

    sorted_qs = sorted(questions, key=sort_key)
    return [q.model_copy(update={"rank": i}) for i, q in enumerate(sorted_qs, start=1)]


def _is_primary_drainage_question(q: ClarifyingQuestion) -> bool:
    text = q.question.lower()
    return (
        "ø100" in text or "evacuation" in text or "évacuation" in text
    ) and ("tie-in" in text or "confirm" in text or "access" in text or "location" in text)


def attach_versioned_fields(brief: ScopeBrief, prov: Provenance) -> ScopeBrief:
    """Populate parallel VersionedField mirrors from flat fields."""
    updates: dict = {}
    if brief.title:
        updates["title_v"] = versioned_field(brief.title, prov)
    if brief.description:
        updates["description_v"] = versioned_field(brief.description, prov)
    if brief.existing_state:
        updates["existing_state_v"] = versioned_field(brief.existing_state, prov)
    if brief.target_state:
        updates["target_state_v"] = versioned_field(brief.target_state, prov)
    return brief.model_copy(update=updates)


def build_material_catalog(prov: Provenance, partition_material: str | None) -> dict[str, MaterialEstimate]:
    """Global material catalog keyed by material_id."""
    placo_name = partition_material or "placo (plasterboard)"

    def m(
        mid: str,
        name: str,
        unit: str,
        confidence: float,
        qty: float | None = None,
        notes: str | None = None,
    ) -> MaterialEstimate:
        return MaterialEstimate(
            material_id=mid,
            name=name,
            unit=unit,
            quantity_estimate=qty,
            quantity_notes=notes,
            provenance=prov,
            confidence=confidence,
        )

    return {
        "mat_placo": m(
            "mat_placo",
            placo_name,
            "m²",
            0.75,
            notes="Partition surface — length × height; confirm on site",
        ),
        "mat_studs": m(
            "mat_studs",
            "Metal stud framing (ossature métallique)",
            "ml",
            0.65,
            notes="Track count from partition length — not measured on drawing",
        ),
        "mat_fixings": m(
            "mat_fixings",
            "Screws and fixings for plasterboard partition",
            "lot",
            0.7,
            notes="Allowance lot",
        ),
        "mat_joint_compound": m(
            "mat_joint_compound",
            "Joint tape and finishing compound",
            "lot",
            0.7,
        ),
        "mat_shower_kit": m(
            "mat_shower_kit",
            "Shower tray / shower kit (staff)",
            "each",
            0.7,
            qty=2,
            notes="Customer requests 2 showers",
        ),
        "mat_mixer": m(
            "mat_mixer",
            "Shower mixer / faucet set",
            "each",
            0.65,
            qty=2,
        ),
        "mat_pipe_fittings": m(
            "mat_pipe_fittings",
            "Plumbing pipe and fittings (showers + hot water)",
            "lot",
            0.6,
            notes="Routing not fully specified",
        ),
        "mat_waterproofing": m(
            "mat_waterproofing",
            "Wet-area waterproofing membrane / kit (DTU 60.1)",
            "m²",
            0.55,
            notes="System not specified — assumption",
        ),
        "mat_evac_100": m(
            "mat_evac_100",
            "PVC evacuation pipe and fittings Ø100",
            "lot",
            0.8,
            notes="Diameter from customer text; length TBC",
        ),
        "mat_opening_reinstatement": m(
            "mat_opening_reinstatement",
            "Wall opening reinstatement materials (lintel/patch as required)",
            "lot",
            0.5,
            notes="Structural detail not confirmed",
        ),
        "mat_water_heater": m(
            "mat_water_heater",
            "Electric water heater (chauffe-eau)",
            "each",
            0.85,
            qty=1,
        ),
        "mat_wh_fittings": m(
            "mat_wh_fittings",
            "Water heater connection fittings",
            "lot",
            0.75,
        ),
        "mat_safety_group": m(
            "mat_safety_group",
            "Safety group / expansion valve (groupe de sécurité)",
            "each",
            0.45,
            qty=1,
            notes="Assumed standard install — not in customer text",
        ),
    }


TASK_MATERIAL_MAP: dict[str, list[str]] = {
    "task_partition": ["mat_placo", "mat_studs", "mat_fixings", "mat_joint_compound"],
    "task_wall_opening": ["mat_opening_reinstatement", "mat_fixings"],
    "task_drain": ["mat_evac_100", "mat_pipe_fittings"],
    "task_wh_install": ["mat_water_heater", "mat_safety_group"],
    "task_wh_connect": ["mat_wh_fittings", "mat_pipe_fittings"],
    "task_showers": [
        "mat_shower_kit",
        "mat_mixer",
        "mat_pipe_fittings",
        "mat_waterproofing",
    ],
}


def materials_for_task(task_id: str, catalog: dict[str, MaterialEstimate]) -> list[MaterialEstimate]:
    ids = TASK_MATERIAL_MAP.get(task_id, [])
    return [catalog[mid] for mid in ids if mid in catalog]
