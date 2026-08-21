from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Protocol

from .domain import CandidateLine, ContentPlan, ScoredCandidate, SongLineSpec, SongSpec
from .scoring import ConstraintScorer


@dataclass(frozen=True, slots=True)
class DraftRequest:
    song: SongSpec
    line: SongLineSpec
    intent: str
    vocabulary: tuple[str, ...]
    persona: str
    count: int = 4
    feedback: tuple[str, ...] = ()


class CandidateProvider(Protocol):
    """Adapter boundary for any current or future language model."""

    def draft(self, request: DraftRequest) -> list[str]: ...


class ContentPlanner:
    def plan(self, song: SongSpec) -> ContentPlan:
        objectives = song.learning_objectives or (f"Explain {song.topic} clearly",)
        intents = tuple(objectives[index % len(objectives)] for index in range(len(song.lines)))
        vocabulary = tuple(dict.fromkeys(word for objective in objectives for word in objective.lower().split()))
        return ContentPlan(song.topic, intents, vocabulary, objectives)


class LyricistAgent:
    def __init__(self, name: str, persona: str, provider: CandidateProvider) -> None:
        self.name = name
        self.persona = persona
        self.provider = provider

    def draft(
        self,
        song: SongSpec,
        line: SongLineSpec,
        plan: ContentPlan,
        feedback: tuple[str, ...] = (),
    ) -> list[CandidateLine]:
        request = DraftRequest(
            song=song,
            line=line,
            intent=plan.line_intents[line.index],
            vocabulary=plan.vocabulary,
            persona=self.persona,
            feedback=feedback,
        )
        return [CandidateLine(text, line.index, self.name) for text in self.provider.draft(request)]


class CriticAgent:
    """A deterministic critic; LLM prose critique can be added without changing selection."""

    def __init__(self, scorer: ConstraintScorer | None = None) -> None:
        self.scorer = scorer or ConstraintScorer()

    def rank(self, candidates: list[CandidateLine], target: SongLineSpec) -> list[ScoredCandidate]:
        return self.scorer.rank(candidates, target)


class RepairAgent:
    def __init__(self, lyricist: LyricistAgent, minimum_score: float = 0.78) -> None:
        self.lyricist = lyricist
        self.minimum_score = minimum_score

    def repair(
        self,
        ranked: list[ScoredCandidate],
        song: SongSpec,
        line: SongLineSpec,
        plan: ContentPlan,
        critic: CriticAgent,
    ) -> list[ScoredCandidate]:
        if not ranked or ranked[0].score.total >= self.minimum_score:
            return ranked
        feedback = ranked[0].score.violations
        repaired = self.lyricist.draft(song, line, plan, feedback)
        return critic.rank([item.candidate for item in ranked] + repaired, line)


def with_keywords(line: SongLineSpec, keywords: tuple[str, ...]) -> SongLineSpec:
    return replace(line, required_keywords=keywords)
