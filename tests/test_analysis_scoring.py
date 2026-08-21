from dataclasses import replace

from parody_generator.analysis import SongAnalyzer
from parody_generator.domain import CandidateLine
from parody_generator.scoring import ConstraintScorer


def test_analysis_builds_line_level_song_ir() -> None:
    song = SongAnalyzer().analyze("We learn tonight\nReturn to light", topic="calculus")
    assert len(song.lines) == 2
    assert song.lines[0].syllable_count > 0
    assert song.lines[0].rhyme_label == song.lines[1].rhyme_label


def test_matching_line_outscores_bad_meter_and_rhyme() -> None:
    target = SongAnalyzer().analyze("We learn tonight", topic="calculus").lines[0]
    scorer = ConstraintScorer()
    matching = scorer.score(CandidateLine("We learn tonight", 0), target)
    mismatch = scorer.score(CandidateLine("A wildly complicated encyclopedia", 0), target)
    assert matching.total > mismatch.total
    assert mismatch.violations


def test_required_keywords_are_enforced() -> None:
    target = SongAnalyzer().analyze("We learn tonight", topic="calculus").lines[0]
    target = replace(target, required_keywords=("derivative",))
    score = ConstraintScorer().score(CandidateLine("We learn tonight", 0), target)
    assert score.keyword == 0.0
    assert any("topic words" in violation for violation in score.violations)
