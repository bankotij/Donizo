"""Shared constants for extractors and fusion."""

from __future__ import annotations

ASSIGNMENT_CUSTOMER_TEXT_CAPTURE = "customer_text_fr"
ASSIGNMENT_DRAWING_CAPTURE = "floor_plan_drawing"
TEXT_EXTRACTOR_ID = "french_rules_v1"
DRAWING_PARSER_PASS1_ID = "drawing_pass1_geometry_v1"
DRAWING_PARSER_PASS2_ID = "drawing_pass2_semantics_v1"
VISION_EXTRACTOR_ID = "vision_multimodal_v1"
AUDIO_EXTRACTOR_ID = "audio_scaffold_v1"
FUSION_ENGINE_ID = "cross_modal_fusion_v1"
READINESS_GATE_ID = "pricing_readiness_v1"

# Assignment-known drawing facts (when image OCR unavailable)
KNOWN_DRAWING_NOTES = [
    "utility/back area roughly rectangular",
    "partition wall indicated for shower zone",
    "drain/evacuation marker near existing wall",
    "dimensions annotated in meters (approximate)",
]

DEFAULT_TVA_RENOVATION_RATE = 0.10  # 10% TVA rénovation — requires confirmation
