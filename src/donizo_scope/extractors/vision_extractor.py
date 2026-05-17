"""Vision extractor with real provider implementations."""

from __future__ import annotations

import base64
import json
import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from donizo_scope.constants import VISION_EXTRACTOR_ID
from donizo_scope.provenance import ModalitySource, Provenance
from donizo_scope.schema import VisionObservation


class ProviderError(Exception):
    """Base provider error."""


class MissingAPIKey(ProviderError):
    def __init__(self, provider: str, env_var: str) -> None:
        super().__init__(f"{provider}: set {env_var} or skip vision extraction")
        self.provider = provider
        self.env_var = env_var


class ProviderUnavailable(ProviderError):
    pass


class BaseVisionProvider(ABC):
    name: str

    @abstractmethod
    def analyze_photo(self, photo_path: Path, photo_id: str) -> VisionObservation: ...


def _encode_image(path: Path) -> tuple[str, str]:
    suffix = path.suffix.lower().lstrip(".")
    media = "jpeg" if suffix in ("jpg", "jpeg") else suffix or "jpeg"
    data = base64.standard_b64encode(path.read_bytes()).decode("ascii")
    return media, data


VISION_PROMPT = """Analyze this renovation site photo for a Paris wine bar utility/back area shower project.
Return JSON with keys: observations (list of strings), existing_space_type, wall_surfaces (list),
floor_type, drain_visible (bool or null), obstructions (list), access_constraints (list), uncertainties (list).
Do not invent facts not visible. Flag uncertainty explicitly."""


_ANTHROPIC_MODEL_FALLBACKS = (
    "claude-sonnet-4-6",
    "claude-sonnet-4-5-20250929",
    "claude-haiku-4-5-20251001",
)


class AnthropicVisionProvider(BaseVisionProvider):
    name = "anthropic"

    def __init__(self) -> None:
        self._api_key = os.environ.get("ANTHROPIC_API_KEY")
        self._model = os.environ.get("ANTHROPIC_VISION_MODEL", "claude-sonnet-4-6")

    def _models_to_try(self) -> list[str]:
        ordered = [self._model] + [m for m in _ANTHROPIC_MODEL_FALLBACKS if m != self._model]
        return ordered

    def analyze_photo(self, photo_path: Path, photo_id: str) -> VisionObservation:
        if not self._api_key:
            raise MissingAPIKey("anthropic", "ANTHROPIC_API_KEY")
        try:
            import anthropic
        except ImportError as e:
            raise ProviderUnavailable("anthropic SDK not installed; pip install anthropic") from e

        media_type, data = _encode_image(photo_path)
        client = anthropic.Anthropic(api_key=self._api_key)
        last_err: Exception | None = None
        for model in self._models_to_try():
            try:
                message = client.messages.create(
                    model=model,
                    max_tokens=1024,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image",
                                    "source": {
                                        "type": "base64",
                                        "media_type": f"image/{media_type}",
                                        "data": data,
                                    },
                                },
                                {"type": "text", "text": VISION_PROMPT},
                            ],
                        }
                    ],
                )
                text = message.content[0].text if message.content else "{}"
                return _parse_vision_json(text, photo_id, self.name, 0.75)
            except Exception as e:
                last_err = e
                err_str = str(e).lower()
                if "not_found" in err_str or "404" in err_str:
                    continue
                raise
        raise ProviderUnavailable(
            f"anthropic vision failed for models {self._models_to_try()}: {last_err}"
        ) from last_err


class OpenAIVisionProvider(BaseVisionProvider):
    name = "openai"

    def __init__(self) -> None:
        self._api_key = os.environ.get("OPENAI_API_KEY")
        self._model = os.environ.get("OPENAI_VISION_MODEL", "gpt-4o")

    def analyze_photo(self, photo_path: Path, photo_id: str) -> VisionObservation:
        if not self._api_key:
            raise MissingAPIKey("openai", "OPENAI_API_KEY")
        try:
            from openai import OpenAI
        except ImportError as e:
            raise ProviderUnavailable("openai SDK not installed") from e

        media_type, data = _encode_image(photo_path)
        client = OpenAI(api_key=self._api_key)
        response = client.chat.completions.create(
            model=self._model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": VISION_PROMPT},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/{media_type};base64,{data}"},
                        },
                    ],
                }
            ],
            response_format={"type": "json_object"},
        )
        text = response.choices[0].message.content or "{}"
        return _parse_vision_json(text, photo_id, self.name, 0.72)


class GeminiVisionProvider(BaseVisionProvider):
    name = "gemini"

    def __init__(self) -> None:
        self._api_key = os.environ.get("GOOGLE_API_KEY")
        self._model = os.environ.get("GEMINI_VISION_MODEL", "gemini-2.0-flash")

    def analyze_photo(self, photo_path: Path, photo_id: str) -> VisionObservation:
        if not self._api_key:
            raise MissingAPIKey("gemini", "GOOGLE_API_KEY")
        try:
            from google import genai
            from google.genai import types
        except ImportError as e:
            raise ProviderUnavailable("google-genai not installed") from e

        client = genai.Client(api_key=self._api_key)
        uploaded = client.files.upload(file=str(photo_path))
        response = client.models.generate_content(
            model=self._model,
            contents=[VISION_PROMPT, uploaded],
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        text = response.text or "{}"
        return _parse_vision_json(text, photo_id, self.name, 0.70)


def _extract_json_object(raw: str) -> str:
    """Strip markdown fences and isolate the first JSON object."""
    import re

    cleaned = raw.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, re.DOTALL)
    if fenced:
        return fenced.group(1)
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        return cleaned[start : end + 1]
    return cleaned


def _sanitize_observations(items: list[Any]) -> list[str]:
    out: list[str] = []
    for item in items:
        text = str(item).strip()
        if not text or text.startswith("```") or text.startswith("{"):
            continue
        out.append(text[:400])
    return out


def _coerce_optional_string(value: Any) -> str | None:
    """Normalize provider JSON when a scalar field is returned as object/list."""
    if value is None:
        return None
    if isinstance(value, str):
        text = value.strip()
        return text or None
    if isinstance(value, dict):
        parts = [f"{k}: {v}" for k, v in value.items() if v is not None]
        return "; ".join(parts)[:500] if parts else None
    if isinstance(value, list):
        return "; ".join(str(x) for x in value if x)[:500] or None
    return str(value)[:500]


def _coerce_string_list(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, list):
        return [str(x)[:400] for x in value if x is not None]
    if isinstance(value, dict):
        return [f"{k}: {v}"[:400] for k, v in value.items()]
    return [str(value)[:400]]


def _parse_vision_json(
    raw: str, photo_id: str, provider: str, confidence: float
) -> VisionObservation:
    try:
        payload: dict[str, Any] = json.loads(_extract_json_object(raw))
    except json.JSONDecodeError:
        payload = {
            "observations": [],
            "uncertainties": ["failed to parse structured JSON from provider response"],
        }

    observations = _sanitize_observations(payload.get("observations", []))

    return VisionObservation(
        photo_id=photo_id,
        observations=observations,
        existing_space_type=_coerce_optional_string(payload.get("existing_space_type")),
        wall_surfaces=_coerce_string_list(payload.get("wall_surfaces", [])),
        floor_type=_coerce_optional_string(payload.get("floor_type")),
        drain_visible=payload.get("drain_visible"),
        obstructions=_coerce_string_list(payload.get("obstructions", [])),
        access_constraints=_coerce_string_list(payload.get("access_constraints", [])),
        uncertainties=_coerce_string_list(payload.get("uncertainties", [])),
        provenance=Provenance(
            modality=ModalitySource.PHOTO,
            capture_id=photo_id,
            extractor_id=f"{VISION_EXTRACTOR_ID}:{provider}",
            confidence=confidence,
        ),
    )


_PROVIDER_KEY_ENV: dict[str, str] = {
    "anthropic": "ANTHROPIC_API_KEY",
    "openai": "OPENAI_API_KEY",
    "gemini": "GOOGLE_API_KEY",
}


def _provider_has_key(provider: BaseVisionProvider) -> bool:
    env = _PROVIDER_KEY_ENV.get(provider.name)
    if not env:
        return True
    key = os.environ.get(env, "")
    return bool(key.strip())


def list_available_providers(
    providers: list[BaseVisionProvider] | None = None,
    *,
    require_env_keys: bool = True,
) -> list[BaseVisionProvider]:
    """Vision providers to run (keyed defaults, or full injected list for tests)."""
    pool = providers or [
        AnthropicVisionProvider(),
        OpenAIVisionProvider(),
        GeminiVisionProvider(),
    ]
    if not require_env_keys:
        return pool
    return [p for p in pool if _provider_has_key(p)]


def use_multi_provider_mode() -> bool:
    """PDF-style: run every available provider when enabled (default true)."""
    forced = os.environ.get("DONIZO_VISION_PROVIDER", "").strip().lower()
    if forced:
        return False
    flag = os.environ.get("DONIZO_VISION_MULTI_PROVIDER", "true").lower()
    return flag in ("1", "true", "yes")


class VisionExtractor:
    """Single- or multi-provider vision extraction."""

    def __init__(
        self,
        providers: list[BaseVisionProvider] | None = None,
        max_photos: int = 2,
        multi_provider: bool | None = None,
    ) -> None:
        self._providers = providers or [
            AnthropicVisionProvider(),
            OpenAIVisionProvider(),
            GeminiVisionProvider(),
        ]
        self._max_photos = max_photos
        self._multi_provider = (
            multi_provider if multi_provider is not None else use_multi_provider_mode()
        )
        # Injected provider list (tests): do not require env keys on mock providers
        self._require_env_keys = providers is None
        self.last_provider_errors: list[str] = []

    def _available_providers(self) -> list[BaseVisionProvider]:
        return list_available_providers(
            self._providers, require_env_keys=self._require_env_keys
        )

    def _select_provider(self) -> BaseVisionProvider:
        forced = os.environ.get("DONIZO_VISION_PROVIDER", "").strip().lower()
        available = self._available_providers()
        if forced:
            for p in self._providers:
                if p.name == forced:
                    if self._require_env_keys and not _provider_has_key(p):
                        env = _PROVIDER_KEY_ENV.get(forced, f"{forced.upper()}_API_KEY")
                        raise MissingAPIKey(forced, env)
                    return p
            raise ProviderUnavailable(f"Unknown DONIZO_VISION_PROVIDER={forced}")
        if not available:
            raise MissingAPIKey(
                "vision",
                "ANTHROPIC_API_KEY or OPENAI_API_KEY or GOOGLE_API_KEY",
            )
        return available[0]

    def _list_photos(self, photos_dir: Path) -> list[Path]:
        if not photos_dir.is_dir():
            return []
        return sorted(
            p
            for p in photos_dir.iterdir()
            if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}
        )[: self._max_photos]

    def extract_from_directory(self, photos_dir: Path) -> list[VisionObservation]:
        if self._multi_provider:
            return self.extract_from_directory_multi(photos_dir)

        photos = self._list_photos(photos_dir)
        if not photos:
            return []

        provider = self._select_provider()
        results: list[VisionObservation] = []
        for photo in photos:
            photo_id = photo.stem
            results.append(provider.analyze_photo(photo, photo_id))
        return results

    def extract_from_directory_multi(self, photos_dir: Path) -> list[VisionObservation]:
        """
        PDF-style multi-provider: each photo is analyzed by every provider with a key.
        Preserves per-provider provenance (extractor_id suffix).
        """
        photos = self._list_photos(photos_dir)
        if not photos:
            return []

        available = self._available_providers()
        if not available:
            raise MissingAPIKey(
                "vision",
                "ANTHROPIC_API_KEY or OPENAI_API_KEY or GOOGLE_API_KEY",
            )

        results: list[VisionObservation] = []
        errors: list[str] = []
        for photo in photos:
            photo_id = photo.stem
            for provider in available:
                try:
                    results.append(provider.analyze_photo(photo, photo_id))
                except Exception as e:
                    err_msg = f"{provider.name}/{photo_id}: {type(e).__name__}: {e}"
                    errors.append(err_msg)
        self.last_provider_errors = errors
        if not results and errors:
            raise ProviderUnavailable("; ".join(errors[:3]))
        return results


def fixture_vision_observation(
    photo_id: str = "fixture_photo",
    drain_visible: bool | None = False,
    provider: str = "fixture",
) -> VisionObservation:
    """Test fixture only — not used in production CLI path."""
    return VisionObservation(
        photo_id=photo_id,
        observations=["stone wall visible", "utility shelving", "no floor drain visible"],
        existing_space_type="back utility / storage area",
        wall_surfaces=["stone", "painted plaster"],
        floor_type="tile or sealed concrete — uncertain",
        drain_visible=drain_visible,
        obstructions=["shelving", "equipment"],
        access_constraints=["narrow access via bar back corridor"],
        uncertainties=["drain location not visible in frame"],
        provenance=Provenance(
            modality=ModalitySource.PHOTO,
            capture_id=photo_id,
            extractor_id=f"{VISION_EXTRACTOR_ID}:{provider}",
            confidence=0.55,
            notes="test fixture",
        ),
    )
