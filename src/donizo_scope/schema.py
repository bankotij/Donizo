"""Pydantic v2 scope brief schema with provenance and versioning."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field, field_validator, model_validator

from donizo_scope.provenance import ConflictRecord, Evidence, GapSeverity, Provenance

T = TypeVar("T")


class VersionedField(BaseModel, Generic[T]):
    """Mutable field with provenance history."""

    current: T
    version: int = 1
    provenance: Provenance
    history: list[dict[str, Any]] = Field(default_factory=list)
    previous_values: list[T] = Field(default_factory=list)

    @model_validator(mode="after")
    def provenance_required(self) -> VersionedField[T]:
        if self.provenance is None:
            raise ValueError("provenance is required for versioned fields")
        return self


class JobCategory(str, Enum):
    INTERIOR_WET_ROOM = "interior_wet_room"
    PARTITIONING = "partitioning"
    PLUMBING = "plumbing"
    FACADE_RENOVATION = "facade_renovation"
    OTHER = "other"


class TaskType(str, Enum):
    PARTITION_WALL = "partition_wall"
    WALL_OPENING = "wall_opening"
    PLUMBING_DRAIN = "plumbing_drain"
    WATER_HEATER = "water_heater"
    SHOWER_INSTALL = "shower_install"
    WATERPROOFING = "waterproofing"
    ELECTRICAL = "electrical"
    SCAFFOLDING = "scaffolding"
    FACADE_REPAIR = "facade_repair"
    OTHER = "other"


class MaterialEstimate(BaseModel):
    material_id: str
    name: str
    unit: str
    quantity_estimate: float | None = None
    quantity_notes: str | None = None
    provenance: Provenance
    confidence: float = Field(ge=0.0, le=1.0)


class Measurement(BaseModel):
    measurement_id: str
    label: str
    value: float
    unit: str
    provenance: Provenance
    confidence: float = Field(ge=0.0, le=1.0)


class Assumption(BaseModel):
    assumption_id: str
    description: str
    severity_if_wrong: GapSeverity = GapSeverity.MUST_HAVE
    provenance: Provenance
    confidence: float = Field(ge=0.0, le=1.0)


class Exclusion(BaseModel):
    exclusion_id: str
    description: str
    provenance: Provenance


class ClarifyingQuestion(BaseModel):
    question_id: str
    question: str
    severity: GapSeverity
    related_field_paths: list[str] = Field(default_factory=list)
    provenance: Provenance
    blocks_pricing: bool = False
    pricing_impact: str = "medium"
    rank: int | None = Field(default=None, description="1 = highest priority after sort")

    @model_validator(mode="after")
    def must_have_blocks_pricing(self) -> ClarifyingQuestion:
        if self.severity == GapSeverity.MUST_HAVE and not self.blocks_pricing:
            object.__setattr__(self, "blocks_pricing", True)
        return self


class RegulatoryContext(BaseModel):
    tva_category_rate: float | None = None
    tva_category_label: str | None = None
    tva_uncertain: bool = False
    permits_required: list[str] = Field(default_factory=list)
    protected_zone_notes: str | None = None
    copropriete_authorization_required: bool | None = None
    provenance: Provenance
    confidence: float = Field(ge=0.0, le=1.0)


class PartitionWallSpec(BaseModel):
    material: str | None = None
    height_m: float | None = None
    full_height: bool | None = None
    provenance: Provenance | None = None
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)


class WaterHeaterSpec(BaseModel):
    installation_required: bool | None = None
    connection_required: bool | None = None
    provenance: Provenance | None = None
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)


class DrainageSpec(BaseModel):
    drain_diameter_mm: int | None = None
    wall_opening_required: bool | None = None
    evacuation_location_known: bool = False
    provenance: Provenance | None = None
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)


class ShowerSpec(BaseModel):
    shower_count: int | None = None
    job_type_label: str | None = None
    operational_target: str | None = None
    provenance: Provenance | None = None
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)


class SiteContext(BaseModel):
    location_description: str | None = None
    venue_type: str | None = None
    city: str | None = "Paris"
    area_description: str | None = None
    provenance: Provenance | None = None


class SpaceState(BaseModel):
    description: str
    observations: list[str] = Field(default_factory=list)
    provenance: Provenance
    confidence: float = Field(ge=0.0, le=1.0)


class FacadeScope(BaseModel):
    """Exterior facade renovation scope (ravalement). Added in schema v0.2."""

    street_facing: bool = True
    surface_description: str | None = None
    scaffolding_required: bool | None = None
    haussmannian: bool | None = None
    protected_zone: bool | None = None
    declaration_prealable: bool | None = None
    batiments_de_france: bool | None = None
    copropriete_authorization: bool | None = None
    room_count: int = 0
    provenance: Provenance | None = None
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)


class Task(BaseModel):
    task_id: str
    task_type: TaskType
    description: str
    point_a_initial_state: str
    point_b_final_state: str
    materials: list[MaterialEstimate] = Field(default_factory=list)
    measurements: list[Measurement] = Field(default_factory=list)
    provenance: Provenance
    confidence: float = Field(ge=0.0, le=1.0)
    dependencies: list[str] = Field(default_factory=list)
    pricing_impact: str = "medium"


class ReadinessCriterion(BaseModel):
    criterion_id: str
    description: str
    passed: bool
    details: str | None = None


class PricingReadiness(BaseModel):
    ready_for_pricing: bool
    ready_for_preliminary_pricing: bool = False
    criteria: list[ReadinessCriterion] = Field(default_factory=list)
    blockers: list[str] = Field(default_factory=list)
    explanation: str = ""


class ExtractionMetadata(BaseModel):
    schema_version: str = "0.1.0"
    extracted_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    extractors_used: list[str] = Field(default_factory=list)
    modalities_present: list[str] = Field(default_factory=list)
    conflicts: list[ConflictRecord] = Field(default_factory=list)
    evidences: list[Evidence] = Field(default_factory=list)
    fusion_engine_id: str | None = None


class ScopeBrief(BaseModel):
    title: str
    description: str
    # Versioned mirrors (mutable-field contract); flat fields kept for downstream compatibility
    title_v: VersionedField[str] | None = None
    description_v: VersionedField[str] | None = None
    existing_state_v: VersionedField[SpaceState] | None = None
    target_state_v: VersionedField[SpaceState] | None = None
    job_category: JobCategory = JobCategory.INTERIOR_WET_ROOM
    site: SiteContext | None = None
    existing_state: SpaceState | None = None
    target_state: SpaceState | None = None
    shower_spec: ShowerSpec | None = None
    partition_wall: PartitionWallSpec | None = None
    water_heater: WaterHeaterSpec | None = None
    drainage: DrainageSpec | None = None
    facade_scope: FacadeScope | None = None
    tasks: list[Task] = Field(default_factory=list)
    materials: list[MaterialEstimate] = Field(default_factory=list)
    measurements: list[Measurement] = Field(default_factory=list)
    assumptions: list[Assumption] = Field(default_factory=list)
    exclusions: list[Exclusion] = Field(default_factory=list)
    clarifying_questions: list[ClarifyingQuestion] = Field(default_factory=list)
    regulatory_context: RegulatoryContext | None = None
    extraction_metadata: ExtractionMetadata = Field(default_factory=ExtractionMetadata)
    pricing_readiness: PricingReadiness | None = None

    @field_validator("clarifying_questions")
    @classmethod
    def validate_questions(cls, qs: list[ClarifyingQuestion]) -> list[ClarifyingQuestion]:
        return qs

    def must_have_unresolved(self) -> bool:
        return any(
            q.severity == GapSeverity.MUST_HAVE and q.blocks_pricing
            for q in self.clarifying_questions
        )


# Partial observation types returned by extractors

class TextObservation(BaseModel):
    shower_count: int | None = None
    job_type_label: str | None = None
    partition_material: str | None = None
    partition_height_m: float | None = None
    partition_full_height: bool | None = None
    wall_opening_required: bool | None = None
    drain_diameter_mm: int | None = None
    water_heater_install: bool | None = None
    water_heater_connect: bool | None = None
    assumptions: list[str] = Field(default_factory=list)
    exclusions: list[str] = Field(default_factory=list)
    clarifying_questions: list[str] = Field(default_factory=list)
    provenance: Provenance


class DrawingPassOneResult(BaseModel):
    dimensions: list[dict[str, Any]] = Field(default_factory=list)
    primitives: list[str] = Field(default_factory=list)
    labels: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    uncertain_readings: list[str] = Field(default_factory=list)
    provenance: Provenance


class DrawingPassTwoResult(BaseModel):
    walls: list[str] = Field(default_factory=list)
    openings: list[str] = Field(default_factory=list)
    fixture_positions: list[str] = Field(default_factory=list)
    shower_layout: str | None = None
    partition_wall_notes: str | None = None
    drain_location_hypothesis: str | None = None
    uncertainties: list[str] = Field(default_factory=list)
    questions: list[str] = Field(default_factory=list)
    provenance: Provenance


class DrawingObservation(BaseModel):
    pass_one: DrawingPassOneResult
    pass_two: DrawingPassTwoResult


class VisionObservation(BaseModel):
    photo_id: str
    observations: list[str] = Field(default_factory=list)
    existing_space_type: str | None = None
    wall_surfaces: list[str] = Field(default_factory=list)
    floor_type: str | None = None
    drain_visible: bool | None = None
    obstructions: list[str] = Field(default_factory=list)
    access_constraints: list[str] = Field(default_factory=list)
    uncertainties: list[str] = Field(default_factory=list)
    provenance: Provenance


class AudioObservation(BaseModel):
    transcript: str
    text_observation: TextObservation | None = None
    provenance: Provenance
