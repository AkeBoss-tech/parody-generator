from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class SongLineSpec:
    """The singable constraints extracted from one source lyric line."""

    index: int
    source_text: str
    syllable_count: int
    stress_pattern: tuple[int, ...]
    rhyme_key: str
    rhyme_label: str = ""
    section: str = "verse"
    required_keywords: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["stress_pattern"] = list(self.stress_pattern)
        value["required_keywords"] = list(self.required_keywords)
        return value


@dataclass(frozen=True, slots=True)
class SongSpec:
    """A model-independent intermediate representation of a song."""

    title: str
    topic: str
    lines: tuple[SongLineSpec, ...]
    learning_objectives: tuple[str, ...] = ()
    language: str = "en"

    def to_dict(self) -> dict[str, Any]:
        return {
            "title": self.title,
            "topic": self.topic,
            "learning_objectives": list(self.learning_objectives),
            "language": self.language,
            "lines": [line.to_dict() for line in self.lines],
        }


@dataclass(frozen=True, slots=True)
class CandidateLine:
    text: str
    line_index: int
    author: str = "unknown"
    rationale: str = ""


@dataclass(frozen=True, slots=True)
class LineScore:
    total: float
    syllable: float
    stress: float
    rhyme: float
    keyword: float
    fluency: float
    violations: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class ScoredCandidate:
    candidate: CandidateLine
    score: LineScore


@dataclass(frozen=True, slots=True)
class ContentPlan:
    topic: str
    line_intents: tuple[str, ...]
    vocabulary: tuple[str, ...]
    facts: tuple[str, ...] = ()
