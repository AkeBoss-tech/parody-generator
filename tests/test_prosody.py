from parody_generator.prosody import (
    count_syllables,
    label_rhyme_scheme,
    rhyme_similarity,
    sequence_similarity,
)


def test_counts_phrase_syllables_without_downloads() -> None:
    assert count_syllables("calculus derivative") == 7


def test_labels_repeated_rhyme_keys() -> None:
    assert label_rhyme_scheme(("AY", "IGHT", "AY")) == ("A", "B", "A")


def test_rhyme_similarity_is_symmetric_for_spelling_keys() -> None:
    assert rhyme_similarity("ation", "ation") == 1.0
    assert rhyme_similarity("ight", "ite") == rhyme_similarity("ite", "ight")


def test_sequence_similarity_penalizes_stress_edits() -> None:
    assert sequence_similarity((1, 0, 1), (1, 0, 1)) == 1.0
    assert sequence_similarity((1, 0, 1), (0, 1, 0)) < 0.5
