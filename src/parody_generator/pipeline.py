from __future__ import annotations

from dataclasses import dataclass

from .agents import ContentPlanner, CriticAgent, LyricistAgent, RepairAgent
from .domain import ScoredCandidate, SongSpec


@dataclass(frozen=True, slots=True)
class LineResult:
    line_index: int
    selected: ScoredCandidate
    alternatives: tuple[ScoredCandidate, ...]


class ParodyPipeline:
    """Plan globally, draft independently, verify deterministically, then repair."""

    def __init__(
        self,
        lyricists: list[LyricistAgent],
        *,
        planner: ContentPlanner | None = None,
        critic: CriticAgent | None = None,
        repair: RepairAgent | None = None,
    ) -> None:
        if not lyricists:
            raise ValueError("at least one lyricist agent is required")
        self.lyricists = lyricists
        self.planner = planner or ContentPlanner()
        self.critic = critic or CriticAgent()
        self.repair = repair

    def run(self, song: SongSpec) -> tuple[LineResult, ...]:
        plan = self.planner.plan(song)
        results: list[LineResult] = []
        for line in song.lines:
            candidates = [
                candidate
                for lyricist in self.lyricists
                for candidate in lyricist.draft(song, line, plan)
            ]
            ranked = self.critic.rank(candidates, line)
            if self.repair:
                ranked = self.repair.repair(ranked, song, line, plan, self.critic)
            if not ranked:
                raise RuntimeError(f"no candidates produced for line {line.index}")
            results.append(LineResult(line.index, ranked[0], tuple(ranked[1:])))
        return tuple(results)
