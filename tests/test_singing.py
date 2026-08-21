import pytest

from parody_generator.singing import PitchFrame, SingingAssessor, cents_difference


def test_cents_difference_is_one_semitone() -> None:
    assert cents_difference(440 * 2 ** (1 / 12), 440) == pytest.approx(100)


def test_singing_assessment_reports_pitch_direction() -> None:
    frames = [
        PitchFrame(0.0, 466.16, 440),
        PitchFrame(0.1, 466.16, 440),
        PitchFrame(0.2, None, 440, voiced=False),
    ]
    report = SingingAssessor().assess(frames)
    assert report.pitch_accuracy == 0.0
    assert report.voiced_coverage == pytest.approx(2 / 3, abs=0.0001)
    assert "Center pitches lower." in report.coaching_cues
