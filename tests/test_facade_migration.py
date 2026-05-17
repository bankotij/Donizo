"""Facade schema migration backward compatibility."""

from donizo_scope.facade import build_facade_scope_brief
from donizo_scope.schema import JobCategory


def test_facade_brief_has_no_shower_spec():
    brief = build_facade_scope_brief()
    assert brief.job_category == JobCategory.FACADE_RENOVATION
    assert brief.shower_spec is None
    assert brief.facade_scope is not None
    assert brief.facade_scope.room_count == 0
    assert brief.facade_scope.scaffolding_required is True
