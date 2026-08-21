from __future__ import annotations

import re
from collections.abc import Iterable
from functools import lru_cache
from importlib.util import find_spec

WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
VOWEL_GROUP_RE = re.compile(r"[aeiouy]+", re.IGNORECASE)

SYLLABLE_OVERRIDES = {
    "every": 2,
    "family": 3,
    "fire": 1,
    "hour": 1,
    "our": 1,
    "science": 2,
    "different": 3,
    "derivative": 4,
    "integral": 3,
    "equation": 3,
}


def words(text: str) -> list[str]:
    return [match.group(0).lower() for match in WORD_RE.finditer(text)]


@lru_cache(maxsize=8192)
def pronunciations(word: str) -> tuple[tuple[str, ...], ...]:
    """Return CMU phones when the optional `pronouncing` extra is installed."""

    if find_spec("pronouncing") is None:
        return ()
    import pronouncing  # type: ignore[import-not-found]

    return tuple(tuple(phone.split()) for phone in pronouncing.phones_for_word(word.lower()))


@lru_cache(maxsize=8192)
def count_word_syllables(word: str) -> int:
    token = re.sub(r"[^a-z]", "", word.lower())
    if not token:
        return 0
    if token in SYLLABLE_OVERRIDES:
        return SYLLABLE_OVERRIDES[token]
    phones = pronunciations(token)
    if phones:
        return min(sum(phone[-1:].isdigit() for phone in pronunciation) for pronunciation in phones)

    groups = VOWEL_GROUP_RE.findall(token)
    count = len(groups)
    if token.endswith("e") and not token.endswith(("le", "ye")) and count > 1:
        count -= 1
    if token.endswith("ed") and len(token) > 3 and token[-3] not in "td" and count > 1:
        count -= 1
    return max(1, count)


def count_syllables(text: str) -> int:
    return sum(count_word_syllables(word) for word in words(text))


@lru_cache(maxsize=8192)
def word_stress(word: str) -> tuple[int, ...]:
    phones = pronunciations(word)
    if phones:
        stresses = tuple(int(phone[-1]) for phone in phones[0] if phone[-1:].isdigit())
        return tuple(1 if stress in (1, 2) else 0 for stress in stresses)
    syllables = count_word_syllables(word)
    if syllables <= 0:
        return ()
    if syllables == 1:
        return (1,)
    primary = syllables - 2 if syllables >= 3 else 0
    return tuple(1 if index == primary else 0 for index in range(syllables))


def stress_pattern(text: str) -> tuple[int, ...]:
    pattern: list[int] = []
    for word in words(text):
        pattern.extend(word_stress(word))
    return tuple(pattern)


def last_word(text: str) -> str:
    tokens = words(text)
    return tokens[-1] if tokens else ""


@lru_cache(maxsize=8192)
def rhyme_key(word: str) -> str:
    """Return phones from the final stressed vowel, with a spelling fallback."""

    phones = pronunciations(word)
    if phones:
        pronunciation = phones[0]
        vowel_indexes = [i for i, phone in enumerate(pronunciation) if phone[-1:].isdigit()]
        stressed = [i for i in vowel_indexes if pronunciation[i].endswith(("1", "2"))]
        start = stressed[-1] if stressed else (vowel_indexes[-1] if vowel_indexes else 0)
        return " ".join(re.sub(r"\d", "", phone) for phone in pronunciation[start:])

    token = re.sub(r"[^a-z]", "", word.lower())
    groups = list(VOWEL_GROUP_RE.finditer(token))
    if not groups:
        return token[-3:]
    return token[groups[-1].start() :]


def line_rhyme_key(text: str) -> str:
    return rhyme_key(last_word(text))


def rhyme_similarity(left: str, right: str) -> float:
    if not left or not right:
        return 0.0
    if left == right:
        return 1.0
    left_parts, right_parts = left.split(), right.split()
    if len(left_parts) > 1 or len(right_parts) > 1:
        matches = 0
        for a, b in zip(reversed(left_parts), reversed(right_parts)):
            if a != b:
                break
            matches += 1
        return matches / max(len(left_parts), len(right_parts))

    suffix = 0
    for a, b in zip(reversed(left), reversed(right)):
        if a != b:
            break
        suffix += 1
    return suffix / max(len(left), len(right))


def label_rhyme_scheme(keys: Iterable[str], threshold: float = 0.6) -> tuple[str, ...]:
    representatives: list[tuple[str, str]] = []
    labels: list[str] = []
    for key in keys:
        match = next(
            (label for representative, label in representatives if rhyme_similarity(key, representative) >= threshold),
            None,
        )
        if match is None:
            index = len(representatives)
            match = chr(ord("A") + index) if index < 26 else f"R{index + 1}"
            representatives.append((key, match))
        labels.append(match)
    return tuple(labels)


def sequence_similarity(left: tuple[int, ...], right: tuple[int, ...]) -> float:
    """Normalized Levenshtein similarity for stress sequences."""

    if not left and not right:
        return 1.0
    previous = list(range(len(right) + 1))
    for i, a in enumerate(left, start=1):
        current = [i]
        for j, b in enumerate(right, start=1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (a != b)))
        previous = current
    return 1.0 - previous[-1] / max(len(left), len(right), 1)
