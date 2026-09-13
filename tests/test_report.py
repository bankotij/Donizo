from pathlib import Path
from donizo_scope.schema import ScopeBrief
from donizo_scope.report import render_report


def test_report_escapes_external_text_and_keeps_blockers():
    brief = ScopeBrief.model_validate_json((Path(__file__).parents[1] / "outputs/scope_brief.json").read_text())
    brief.title = '<script>alert("x")</script>'
    report = render_report(brief)
    assert '<script>' not in report
    assert '&lt;script&gt;' in report
    assert 'Questions to resolve' in report
    assert 'Blocks final pricing' in report
    assert "default-src 'none'" in report


def test_report_recomputes_stale_readiness():
    brief = ScopeBrief.model_validate_json((Path(__file__).parents[1] / "outputs/scope_brief.json").read_text())
    brief.pricing_readiness.ready_for_pricing = True
    brief.pricing_readiness.explanation = 'OLD VERDICT'
    report = render_report(brief)
    assert 'OLD VERDICT' not in report
    assert 'Not ready' in report


def test_text_only_cli_skips_vision_without_constructing_provider(tmp_path, monkeypatch):
    from typer.testing import CliRunner
    from donizo_scope.cli import app
    import donizo_scope.cli as cli
    source = Path(__file__).parents[1] / "data/input/customer_text_fr.txt"
    (tmp_path / "customer_text_fr.txt").write_text(source.read_text())
    calls = []
    def unexpected_provider(**kwargs):
        calls.append(kwargs)
        raise AssertionError("Vision must not start without images")
    monkeypatch.setattr(cli, "VisionExtractor", unexpected_provider)
    result = CliRunner().invoke(app, ["run", "--input", str(tmp_path), "--output", str(tmp_path / "brief.json")])
    assert result.exit_code == 0, result.output
    assert not calls
    assert "No photos found" in result.output
