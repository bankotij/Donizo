"""Deterministic French text extractor (no API keys required)."""

from __future__ import annotations

import re

from donizo_scope.constants import ASSIGNMENT_CUSTOMER_TEXT_CAPTURE, TEXT_EXTRACTOR_ID
from donizo_scope.provenance import ModalitySource, Provenance
from donizo_scope.schema import TextObservation


def _prov(confidence: float, notes: str | None = None) -> Provenance:
    return Provenance(
        modality=ModalitySource.TEXT,
        capture_id=ASSIGNMENT_CUSTOMER_TEXT_CAPTURE,
        extractor_id=TEXT_EXTRACTOR_ID,
        confidence=confidence,
        notes=notes,
    )


def extract_french_text(text: str) -> TextObservation:
    """Parse renovation scope from French customer text using rules/regex."""
    normalized = " ".join(text.lower().split())

    shower_count: int | None = None
    m_showers = re.search(r"(?:création de|creation de)?\s*(\d+)\s*douches?", normalized)
    if m_showers:
        shower_count = int(m_showers.group(1))
    elif "deux douches" in normalized or "2 douches" in normalized:
        shower_count = 2

    job_type_label: str | None = None
    if "vestiaires" in normalized or "vestiaire" in normalized:
        job_type_label = "douches vestiaires (staff changing-room showers)"
    elif shower_count:
        job_type_label = "staff showers"

    partition_material: str | None = None
    if "placo" in normalized:
        partition_material = "placo (plasterboard)"
    elif "plâtre" in normalized or "platre" in normalized:
        partition_material = "plasterboard"

    partition_height_m: float | None = None
    m_height = re.search(r"(\d+(?:[.,]\d+)?)\s*m[eè]tres?", normalized)
    if m_height:
        partition_height_m = float(m_height.group(1).replace(",", "."))
    elif "2 m" in normalized or "deux m" in normalized:
        partition_height_m = 2.0

    partition_full_height: bool | None = None
    if "pas pleine hauteur" in normalized or "pas pleine hauteur" in text.lower():
        partition_full_height = False
    elif "pleine hauteur" in normalized and "pas pleine" not in normalized:
        partition_full_height = True

    wall_opening_required = (
        "ouverture mur" in normalized
        or "ouverture du mur" in normalized
        or "ouverture" in normalized and "mur" in normalized
    )

    drain_diameter_mm: int | None = None
    m_drain = re.search(r"[ée]vacuation\s*(\d+)", normalized)
    if m_drain:
        drain_diameter_mm = int(m_drain.group(1))
    elif re.search(r"\b100\b", normalized) and ("evacuation" in normalized or "évacuation" in text.lower()):
        drain_diameter_mm = 100

    water_heater_install = "installation" in normalized and (
        "chauffe" in normalized or "chauffe-eau" in normalized or "chauffe eau" in normalized
    )
    water_heater_connect = "raccordement" in normalized or (
        water_heater_install and "et" in normalized
    )

    assumptions: list[str] = []
    exclusions: list[str] = []
    clarifying_questions: list[str] = []

    if shower_count:
        assumptions.append(
            "Customer-requested count of showers; layout per drawing/site to confirm."
        )
    if drain_diameter_mm and not re.search(r"récupérer|recuperer|emplacement|où|ou ", normalized):
        clarifying_questions.append(
            "Confirm exact drainage/evacuation tie-in location and path through existing wall."
        )
    if wall_opening_required:
        assumptions.append(
            "Wall opening assumed for access to existing Ø100 evacuation; structural check not confirmed."
        )

    clarifying_questions.extend(
        [
            "Confirm wet-room waterproofing system (DTU 60.11) and floor build-up.",
            "Confirm electrical supply for water heater and shower areas (NF C 15-100).",
            "Confirm whether full-height partition is required for fire/acoustic separation.",
        ]
    )

    exclusions.extend(
        [
            "Decorative finishes beyond wet-area kit unless specified.",
            "Asbestos/lead survey if pre-1949 substrates — not mentioned in brief.",
        ]
    )

    confidence_base = 0.92 if shower_count and partition_height_m else 0.75

    return TextObservation(
        shower_count=shower_count,
        job_type_label=job_type_label,
        partition_material=partition_material,
        partition_height_m=partition_height_m,
        partition_full_height=partition_full_height,
        wall_opening_required=wall_opening_required or None,
        drain_diameter_mm=drain_diameter_mm,
        water_heater_install=water_heater_install or None,
        water_heater_connect=water_heater_connect or None,
        assumptions=assumptions,
        exclusions=exclusions,
        clarifying_questions=clarifying_questions,
        provenance=_prov(confidence_base, notes="deterministic regex/rules parser"),
    )


def load_and_extract(path: str) -> TextObservation:
    with open(path, encoding="utf-8") as f:
        return extract_french_text(f.read())
