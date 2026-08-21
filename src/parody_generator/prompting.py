from __future__ import annotations

import json

from .agents import DraftRequest

SYSTEM_PROMPT = """You are one lyricist in a constraint-first parody writing ensemble.
Write original educational lyrics; do not reproduce source lyrics beyond the minimum needed to
describe rhythm. Preserve the requested syllable count, stress contour, and rhyme target. Factual
accuracy beats cleverness. Return JSON only in the requested shape."""


def build_draft_prompt(request: DraftRequest) -> tuple[str, str, dict[str, object]]:
    """Create a provider-neutral structured-generation request."""

    line = request.line
    payload = {
        "topic": request.song.topic,
        "learning_objectives": list(request.song.learning_objectives),
        "line_index": line.index,
        "source_line_for_meter_analysis_only": line.source_text,
        "target_syllables": line.syllable_count,
        "target_stress": list(line.stress_pattern),
        "target_rhyme_key": line.rhyme_key,
        "rhyme_label": line.rhyme_label,
        "content_intent": request.intent,
        "preferred_vocabulary": list(request.vocabulary),
        "persona": request.persona,
        "critic_feedback": list(request.feedback),
        "candidate_count": request.count,
    }
    schema: dict[str, object] = {
        "type": "object",
        "properties": {
            "candidates": {
                "type": "array",
                "minItems": request.count,
                "maxItems": request.count,
                "items": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "rationale": {"type": "string"},
                    },
                    "required": ["text", "rationale"],
                    "additionalProperties": False,
                },
            }
        },
        "required": ["candidates"],
        "additionalProperties": False,
    }
    return SYSTEM_PROMPT, json.dumps(payload, indent=2), schema
