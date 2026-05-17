"""Provenance and evidence models."""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class ModalitySource(str, Enum):
    TEXT = "text"
    PHOTO = "photo"
    DRAWING = "drawing"
    AUDIO = "audio"
    INFERENCE = "inference"
    MANUAL = "manual"


class GapSeverity(str, Enum):
    MUST_HAVE = "must_have"
    NICE_TO_HAVE = "nice_to_have"
    IGNORE = "ignore"


class Provenance(BaseModel):
    modality: ModalitySource
    capture_id: str = Field(description="Stable id for source artifact, e.g. customer_text_fr")
    extractor_id: str = Field(description="Extractor or provider identifier")
    confidence: float = Field(ge=0.0, le=1.0)
    notes: str | None = None

    @field_validator("confidence")
    @classmethod
    def validate_confidence(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError("confidence must be between 0 and 1")
        return v


class Evidence(BaseModel):
    """Preserved observation that may conflict with another source."""

    field_path: str
    value: Any
    provenance: Provenance
    conflicts_with: list[str] = Field(default_factory=list)


class ConflictRecord(BaseModel):
    field_path: str
    values: list[Any]
    evidences: list[Evidence]
    pricing_impact: str = "unknown"
    resolved_value: Any | None = None
    resolution_notes: str | None = None
