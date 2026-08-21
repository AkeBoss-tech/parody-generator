import pytest

from parody_generator.agents import LyricistAgent
from parody_generator.analysis import SongAnalyzer
from parody_generator.pipeline import ParodyPipeline


class StubProvider:
    def __init__(self, candidates: list[str]) -> None:
        self.candidates = candidates

    def draft(self, request):
        return self.candidates


def test_pipeline_selects_verified_candidate() -> None:
    song = SongAnalyzer().analyze("We learn tonight", topic="calculus")
    weak = LyricistAgent("weak", "verbose", StubProvider(["encyclopedia terminology everywhere"]))
    strong = LyricistAgent("strong", "meter-first", StubProvider(["We learn tonight"]))
    result = ParodyPipeline([weak, strong]).run(song)
    assert result[0].selected.candidate.author == "strong"


def test_pipeline_requires_a_lyricist() -> None:
    with pytest.raises(ValueError, match="lyricist"):
        ParodyPipeline([])
