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
