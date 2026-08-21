from __future__ import annotations

import math
import statistics
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class PitchFrame:
    time_seconds: float
    observed_hz: float | None
    target_hz: float | None
    voiced: bool = True


@dataclass(frozen=True, slots=True)
class PracticeReport:
    pitch_accuracy: float
    mean_absolute_cents: float
    pitch_stability_cents: float
    voiced_coverage: float
    coaching_cues: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def cents_difference(observed_hz: float, target_hz: float) -> float:
    if observed_hz <= 0 or target_hz <= 0:
        raise ValueError("frequencies must be positive")
    return 1200.0 * math.log2(observed_hz / target_hz)


class SingingAssessor:
    """Assess an already-extracted F0 track; audio/F0 extractors plug in upstream."""

    def assess(self, frames: Iterable[PitchFrame], tolerance_cents: float = 50.0) -> PracticeReport:
        materialized = tuple(frames)
        if not materialized:
            raise ValueError("at least one pitch frame is required")
        eligible = [frame for frame in materialized if frame.target_hz and frame.target_hz > 0]
        measured = [
            frame
            for frame in eligible
            if frame.voiced and frame.observed_hz is not None and frame.observed_hz > 0
        ]
        errors = [cents_difference(frame.observed_hz or 0, frame.target_hz or 0) for frame in measured]
        absolute = [abs(error) for error in errors]
        accuracy = sum(error <= tolerance_cents for error in absolute) / len(eligible) if eligible else 0.0
        coverage = len(measured) / len(eligible) if eligible else 0.0
        mean_absolute = statistics.fmean(absolute) if absolute else float("inf")
        stability = statistics.pstdev(errors) if len(errors) > 1 else 0.0

        cues: list[str] = []
        if coverage < 0.85:
            cues.append("Sustain voiced vowels through more of each target note.")
        if mean_absolute > tolerance_cents:
            direction = statistics.fmean(errors) if errors else 0.0
            cues.append("Center pitches lower." if direction > 0 else "Center pitches higher.")
        if stability > 35:
            cues.append("Practice steady sustained notes before adding vibrato.")
        if not cues:
            cues.append("Pitch center and stability are within the current targets.")
        return PracticeReport(
            pitch_accuracy=round(accuracy, 4),
            mean_absolute_cents=round(mean_absolute, 2),
            pitch_stability_cents=round(stability, 2),
            voiced_coverage=round(coverage, 4),
            coaching_cues=tuple(cues),
        )
