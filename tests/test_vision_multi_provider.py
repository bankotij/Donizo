"""Multi-provider vision (PDF-style) — no live API keys."""

from pathlib import Path

import pytest

from donizo_scope.extractors.vision_extractor import (
    BaseVisionProvider,
    VisionExtractor,
    fixture_vision_observation,
    list_available_providers,
    use_multi_provider_mode,
)
from donizo_scope.fusion import fuse_observations
from donizo_scope.extractors.text_extractor import extract_french_text


class _MockVisionProvider(BaseVisionProvider):
    def __init__(self, name: str, drain_visible: bool | None) -> None:
        self.name = name
        self._drain_visible = drain_visible

    def analyze_photo(self, photo_path: Path, photo_id: str):
        return fixture_vision_observation(
            photo_id, drain_visible=self._drain_visible, provider=self.name
        )


@pytest.fixture
def photos_dir(tmp_path: Path) -> Path:
    """Minimal photo dir using committed assignment asset if present."""
    src = Path("data/input/photos/photo_01.png")
    d = tmp_path / "photos"
    d.mkdir()
    if src.exists():
        (d / "photo_01.png").write_bytes(src.read_bytes())
    else:
        (d / "photo_01.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    return d


def test_list_available_providers_respects_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    available = list_available_providers()
    names = {p.name for p in available}
    assert names == {"anthropic"}


def test_multi_provider_runs_each_provider_per_photo(photos_dir: Path) -> None:
    providers = [
        _MockVisionProvider("anthropic", drain_visible=False),
        _MockVisionProvider("gemini", drain_visible=True),
    ]
    extractor = VisionExtractor(
        providers=providers, max_photos=1, multi_provider=True
    )
    results = extractor.extract_from_directory(photos_dir)
    assert len(results) == 2
    provider_names = {
        r.provenance.extractor_id.split(":")[-1] for r in results
    }
    assert provider_names == {"anthropic", "gemini"}
    assert all(r.photo_id == "photo_01" for r in results)


def test_multi_provider_cross_provider_conflict_in_fusion(photos_dir: Path) -> None:
    text = extract_french_text(
        "Création de 2 douches vestiaires. Ouverture mur évacuation 100."
    )
    vision = VisionExtractor(
        providers=[
            _MockVisionProvider("anthropic", False),
            _MockVisionProvider("gemini", True),
        ],
        max_photos=1,
        multi_provider=True,
    ).extract_from_directory(photos_dir)
    brief = fuse_observations(text=text, vision=vision)
    paths = [c.field_path for c in brief.extraction_metadata.conflicts]
    assert any("drainage.visibility.photo_01" in p for p in paths)


def test_single_provider_when_forced(monkeypatch: pytest.MonkeyPatch, photos_dir: Path) -> None:
    monkeypatch.setenv("DONIZO_VISION_PROVIDER", "gemini")
    monkeypatch.setenv("DONIZO_VISION_MULTI_PROVIDER", "true")
    assert use_multi_provider_mode() is False
    providers = [
        _MockVisionProvider("anthropic", False),
        _MockVisionProvider("gemini", True),
    ]
    extractor = VisionExtractor(providers=providers, max_photos=1)
    results = extractor.extract_from_directory(photos_dir)
    assert len(results) == 1
    assert results[0].provenance.extractor_id.endswith(":gemini")
