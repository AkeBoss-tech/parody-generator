from __future__ import annotations

from collections.abc import Callable

from .agents import CandidateProvider, DraftRequest


class CallableProvider(CandidateProvider):
    """Wrap an SDK-specific function without coupling the core to one vendor."""

    def __init__(self, function: Callable[[DraftRequest], list[str]]) -> None:
        self.function = function

    def draft(self, request: DraftRequest) -> list[str]:
        return self.function(request)


class RuleBasedDemoProvider(CandidateProvider):
    """Offline smoke-test provider. It is intentionally simple, not a quality lyricist."""

    def draft(self, request: DraftRequest) -> list[str]:
        source = request.line.source_text
        topic = request.song.topic.strip()
        intent = request.intent.rstrip(".")
        seeds = [
            f"{topic}: {intent}",
            f"Learn {topic} as the rhythm carries on",
            f"{intent}, and sing the reason why",
            source,
        ]
        if request.feedback:
            seeds.insert(0, f"{intent} in {topic}")
        return seeds[: request.count]
