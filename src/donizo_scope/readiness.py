"""Pricing readiness gate with explicit criteria."""

from __future__ import annotations

from donizo_scope.constants import READINESS_GATE_ID
from donizo_scope.provenance import GapSeverity
from donizo_scope.schema import PricingReadiness, ReadinessCriterion, ScopeBrief


def evaluate_pricing_readiness(brief: ScopeBrief) -> PricingReadiness:
    criteria: list[ReadinessCriterion] = []
    blockers: list[str] = []

    def add(cid: str, desc: str, passed: bool, details: str | None = None) -> None:
        criteria.append(
            ReadinessCriterion(criterion_id=cid, description=desc, passed=passed, details=details)
        )
        if not passed:
            blockers.append(f"{cid}: {desc}")

    is_facade = brief.job_category.value == "facade_renovation" or brief.facade_scope is not None

    # Job type known
    if is_facade:
        job_ok = bool(brief.facade_scope and brief.facade_scope.surface_description)
        add("job_type_known", "Job type identified (facade ravalement)", job_ok)
    else:
        job_ok = bool(
            brief.shower_spec
            and brief.shower_spec.job_type_label
            and "douche" in brief.shower_spec.job_type_label.lower()
        )
        add("job_type_known", "Job type identified (staff showers / douches vestiaires)", job_ok)

    if is_facade:
        count_ok = brief.facade_scope is not None and brief.facade_scope.room_count == 0
        add("interior_scope_n/a", "Facade job: no interior room count required", count_ok)
    else:
        count_ok = bool(brief.shower_spec and brief.shower_spec.shower_count is not None)
        add(
            "shower_count_known",
            "Number of showers known",
            count_ok,
            str(brief.shower_spec.shower_count) if brief.shower_spec else None,
        )

    if not is_facade:
        wh_ok = bool(
            brief.water_heater
            and brief.water_heater.installation_required is not None
            and brief.water_heater.connection_required is not None
        )
        add("water_heater_scope_known", "Water heater install and connection scope known", wh_ok)

    if is_facade:
        scaffold_ok = bool(brief.facade_scope and brief.facade_scope.scaffolding_required is not None)
        add("scaffolding_scope_known", "Scaffolding requirement documented", scaffold_ok)
    else:
        drain_q = any(
            "drain" in q.question.lower()
            or "évacuation" in q.question.lower()
            or "evacuation" in q.question.lower()
            for q in brief.clarifying_questions
        )
        drain_ok = bool(
            brief.drainage
            and (brief.drainage.drain_diameter_mm or drain_q or brief.drainage.wall_opening_required)
        )
        add(
            "drainage_addressed",
            "Drainage diameter or access question/assumption present",
            drain_ok,
        )

    if not is_facade:
        part_ok = bool(brief.partition_wall and brief.partition_wall.height_m is not None)
        add("partition_height_known", "Partition wall height known", part_ok)

    if is_facade:
        surface_ok = bool(brief.facade_scope and brief.facade_scope.surface_description)
        add(
            "facade_surface_described",
            "Facade surface scope described for quantification",
            surface_ok,
        )
    else:
        dims_ok = bool(brief.measurements) or any(
            "dimension" in q.question.lower() or "mesure" in q.question.lower()
            for q in brief.clarifying_questions
        )
        add(
            "dimensions_or_question",
            "Sufficient dimensions for area estimate OR measurement question raised",
            dims_ok,
        )

    # Regulatory / TVA
    reg_ok = bool(
        brief.regulatory_context
        and (
            brief.regulatory_context.tva_category_rate is not None
            or brief.regulatory_context.tva_uncertain
        )
    )
    add(
        "regulatory_or_tva_flag",
        "TVA/regulatory category present or uncertainty flagged",
        reg_ok,
    )

    # Must-have questions surfaced (not necessarily resolved)
    must_have = [q for q in brief.clarifying_questions if q.severity == GapSeverity.MUST_HAVE]
    add(
        "must_have_questions_surfaced",
        "Must-have clarifying questions documented",
        len(must_have) > 0 or not brief.must_have_unresolved(),
        f"{len(must_have)} must-have questions",
    )

    # Unresolved must-have blockers
    unresolved = [q for q in brief.clarifying_questions if q.blocks_pricing]
    no_blocking = len(unresolved) == 0
    add(
        "no_unresolved_pricing_blockers",
        "No unresolved must-have questions blocking pricing",
        no_blocking,
        f"{len(unresolved)} blocking" if unresolved else "clear",
    )

    # Critical fields present
    schema_ok = bool(brief.title and brief.target_state and brief.tasks)
    add("schema_complete", "Core scope brief fields populated", schema_ok)

    ready = all(c.passed for c in criteria)
    preliminary = not ready and schema_ok and count_ok and job_ok

    explanation = (
        "Ready for pricing: all criteria passed."
        if ready
        else (
            "Not ready for final pricing; preliminary estimate possible with stated blockers."
            if preliminary
            else "Not ready: missing critical scope elements."
        )
    )

    return PricingReadiness(
        ready_for_pricing=ready,
        ready_for_preliminary_pricing=preliminary,
        criteria=criteria,
        blockers=blockers,
        explanation=explanation,
    )


def apply_readiness(brief: ScopeBrief) -> ScopeBrief:
    brief.pricing_readiness = evaluate_pricing_readiness(brief)
    return brief
