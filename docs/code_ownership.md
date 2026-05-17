# Code ownership — five non-obvious lines

_Line numbers refer to final codebase; re-run `rg -n` if files shift._

| File | Line | Line content | Explanation | Why it exists |
|------|-----:|--------------|-------------|---------------|
| `fusion.py` | 113 | `resolution_notes="Text customer spec retained; drawing dimension flagged."` | Documents merge policy when drawing height ≠ text | Prevents silent overwrite; auditable for pricing disputes |
| `readiness.py` | 116 | `len(must_have) > 0 or not brief.must_have_unresolved()` | Passes criterion if questions exist OR none blocking | Surfaces questions without requiring zero blockers for preliminary path |
| `schema.py` | 96–97 | `must_have_blocks_pricing` sets `blocks_pricing=True` | Validator enforces must-have → pricing block | Ensures pricing gate cannot ignore critical gaps |
| `vision_extractor.py` | 169 | `uncertainties": ["failed to parse structured JSON"]` | Degrades to raw snippet on JSON parse fail | Real provider output is messy; pipeline must not crash |
| `text_extractor.py` | 53 | `if "pas pleine hauteur" in normalized` | Negation-aware partial-height rule | French negation is a common extraction bug class |
