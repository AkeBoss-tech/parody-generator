from __future__ import annotations

import math
import re
from dataclasses import dataclass
from itertools import pairwise

from .domain import CandidateLine, LineScore, ScoredCandidate, SongLineSpec
from .prosody import (
    count_syllables,
    line_rhyme_key,
    rhyme_similarity,
    sequence_similarity,
    stress_pattern,
    words,
)


@dataclass(frozen=True, slots=True)
class ScoreWeights:
    syllable: float = 0.30
    stress: float = 0.25
    rhyme: float = 0.20
    keyword: float = 0.15
    fluency: float = 0.10


class ConstraintScorer:
    def __init__(self, weights: ScoreWeights | None = None) -> None:
        self.weights = weights or ScoreWeights()

    def score(self, candidate: CandidateLine, target: SongLineSpec) -> LineScore:
        actual_syllables = count_syllables(candidate.text)
        difference = abs(actual_syllables - target.syllable_count)
        syllable = math.exp(-difference / max(target.syllable_count * 0.25, 1.0))
        stress = sequence_similarity(stress_pattern(candidate.text), target.stress_pattern)
        rhyme = rhyme_similarity(line_rhyme_key(candidate.text), target.rhyme_key)

        candidate_words = set(words(candidate.text))
        required = {word.lower() for word in target.required_keywords}
        keyword = len(candidate_words & required) / len(required) if required else 1.0
        fluency = self._fluency(candidate.text)

        values = (syllable, stress, rhyme, keyword, fluency)
        weights = self.weights
        total = sum(
            value * weight
            for value, weight in zip(
                values,
                (weights.syllable, weights.stress, weights.rhyme, weights.keyword, weights.fluency),
            )
        )
        violations: list[str] = []
        if difference:
            violations.append(f"syllable count is {actual_syllables}; target is {target.syllable_count}")
        if rhyme < 0.6:
            violations.append(f"ending does not rhyme closely with /{target.rhyme_key}/")
        if stress < 0.7:
            violations.append("stress pattern needs revision")
        if keyword < 1.0:
            violations.append("missing one or more required topic words")
        return LineScore(
            total=round(total, 4),
            syllable=round(syllable, 4),
            stress=round(stress, 4),
            rhyme=round(rhyme, 4),
            keyword=round(keyword, 4),
            fluency=round(fluency, 4),
            violations=tuple(violations),
        )

    @staticmethod
    def _fluency(text: str) -> float:
        tokens = words(text)
        if not tokens:
            return 0.0
        repeated = sum(a == b for a, b in pairwise(tokens))
        odd_punctuation = len(re.findall(r"[^\w\s'.,!?-]", text))
        return max(0.0, 1.0 - 0.2 * repeated - 0.1 * odd_punctuation)

    def rank(self, candidates: list[CandidateLine], target: SongLineSpec) -> list[ScoredCandidate]:
        scored = [ScoredCandidate(candidate, self.score(candidate, target)) for candidate in candidates]
        return sorted(scored, key=lambda item: item.score.total, reverse=True)
