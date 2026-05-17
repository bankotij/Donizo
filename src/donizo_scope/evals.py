"""Evaluation harness against ground truth assertions."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from donizo_scope.schema import ScopeBrief


def _get_path(obj: Any, path: str) -> Any:
    cur = obj
    for part in path.split("."):
        if cur is None:
            return None
        if isinstance(cur, dict):
            cur = cur.get(part)
        else:
            cur = getattr(cur, part, None)
    return cur


def _normalize_brief(data: dict[str, Any] | ScopeBrief) -> dict[str, Any]:
    if isinstance(data, ScopeBrief):
        return data.model_dump(mode="json")
    return data


def run_eval(
    scope_path: Path,
    ground_truth_path: Path,
) -> dict[str, Any]:
    scope_data = json.loads(scope_path.read_text(encoding="utf-8"))
    gt = json.loads(ground_truth_path.read_text(encoding="utf-8"))
    assertions: list[dict[str, Any]] = gt.get("assertions", [])

    passed: list[str] = []
    failed: list[str] = []
    missing: list[str] = []

    field_types: dict[str, list[bool]] = {}

    for a in assertions:
        aid = a["id"]
        ftype = a.get("field_type", "general")
        field_types.setdefault(ftype, [])

        actual = _get_path(scope_data, a["path"])
        if actual is None and a.get("optional_check"):
            missing.append(aid)
            field_types[ftype].append(False)
            continue

        ok = _evaluate_assertion(actual, a, scope_data)
        field_types[ftype].append(ok)
        if ok:
            passed.append(aid)
        else:
            failed.append(aid)

    precision_recall: dict[str, dict[str, float]] = {}
    for ftype, results in field_types.items():
        if not results:
            continue
        tp = sum(1 for r in results if r)
        precision_recall[ftype] = {
            "precision": tp / len(results) if results else 0.0,
            "recall": tp / len(results) if results else 0.0,
            "assertions": len(results),
        }

    return {
        "passed_assertions": passed,
        "failed_assertions": failed,
        "missing_fields": missing,
        "precision_per_field_type": {k: v["precision"] for k, v in precision_recall.items()},
        "recall_per_field_type": {k: v["recall"] for k, v in precision_recall.items()},
        "field_type_details": precision_recall,
        "notes": gt.get("notes", ""),
        "summary": {
            "total": len(assertions),
            "passed": len(passed),
            "failed": len(failed),
            "pass_rate": len(passed) / len(assertions) if assertions else 0.0,
        },
    }


def _evaluate_assertion(actual: Any, assertion: dict[str, Any], scope: dict[str, Any]) -> bool:
    op = assertion.get("operator", "eq")
    expected = assertion.get("expected")

    if op == "eq":
        return actual == expected
    if op == "gte":
        return actual is not None and actual >= expected
    if op == "contains":
        if actual is None:
            return False
        text = str(actual).lower()
        if isinstance(expected, list):
            return any(e.lower() in text for e in expected)
        return str(expected).lower() in text
    if op == "includes_material":
        mats = actual or []
        names = " ".join(
            (m.get("name", "") if isinstance(m, dict) else getattr(m, "name", "")) for m in mats
        ).lower()
        return any(k.lower() in names for k in (expected if isinstance(expected, list) else [expected]))
    if op == "question_contains":
        qs = actual or []
        needles = expected if isinstance(expected, list) else [expected]
        for q in qs:
            text = q.get("question", "") if isinstance(q, dict) else getattr(q, "question", "")
            if any(n.lower() in text.lower() for n in needles):
                return True
        return False
    if op == "tva_or_uncertain":
        if actual is None:
            return False
        rate = _get_path(actual, "tva_category_rate") if isinstance(actual, dict) else actual.get("tva_category_rate")
        uncertain = _get_path(actual, "tva_uncertain") if isinstance(actual, dict) else actual.get("tva_uncertain")
        if rate == 0.1 or rate == 0.10:
            return True
        return bool(uncertain)
    if op == "target_includes_showers":
        desc = ""
        if isinstance(actual, dict):
            desc = (actual.get("description") or "") + " ".join(actual.get("observations") or [])
        return "two" in desc.lower() and "shower" in desc.lower()
    return False


def write_eval_results(result: dict[str, Any], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
