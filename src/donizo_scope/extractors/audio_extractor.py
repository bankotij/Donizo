"""Audio extractor scaffold — transcriber-injectable."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from pydantic import BaseModel, Field

from donizo_scope.constants import ASSIGNMENT_CUSTOMER_TEXT_CAPTURE, AUDIO_EXTRACTOR_ID
from donizo_scope.extractors.text_extractor import extract_french_text
from donizo_scope.provenance import ModalitySource, Provenance
from donizo_scope.schema import AudioObservation, TextObservation


class TranscriptionResult(BaseModel):
    transcript: str
    language: str = "fr"
    duration_seconds: float | None = None
    capture_id: str = "voice_note_demo"


@runtime_checkable
class BaseTranscriber(Protocol):
    def transcribe(self, audio_path: str) -> TranscriptionResult: ...


class MockTranscriber:
    """Synthetic French voice note consistent with assignment (demo only)."""

    def transcribe(self, audio_path: str) -> TranscriptionResult:
        return TranscriptionResult(
            transcript=(
                "Il faut créer deux douches pour le personnel, avec une cloison en placo "
                "de deux mètres, récupérer l'évacuation de cent, et installer un chauffe-eau."
            ),
            capture_id="mock_voice_note",
        )


class AudioExtractor:
    def __init__(self, transcriber: BaseTranscriber) -> None:
        self._transcriber = transcriber

    def extract(self, audio_path: str) -> AudioObservation:
        result = self._transcriber.transcribe(audio_path)
        text_obs = extract_french_text(result.transcript)
        # Re-tag provenance as audio-derived
        audio_prov = Provenance(
            modality=ModalitySource.AUDIO,
            capture_id=result.capture_id,
            extractor_id=AUDIO_EXTRACTOR_ID,
            confidence=min(text_obs.provenance.confidence, 0.88),
            notes="transcribed then parsed with text rules",
        )
        text_obs = TextObservation(
            **text_obs.model_dump(exclude={"provenance"}),
            provenance=audio_prov,
        )
        return AudioObservation(
            transcript=result.transcript,
            text_observation=text_obs,
            provenance=audio_prov,
        )
