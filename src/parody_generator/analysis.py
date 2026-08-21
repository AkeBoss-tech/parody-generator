from __future__ import annotations

from .domain import SongLineSpec, SongSpec
from .prosody import count_syllables, label_rhyme_scheme, line_rhyme_key, stress_pattern


class SongAnalyzer:
    """Extract model-independent lyric constraints from source lyrics."""

    def analyze(
        self,
        lyrics: str,
        *,
        topic: str,
        title: str = "Untitled parody",
        learning_objectives: tuple[str, ...] = (),
    ) -> SongSpec:
        raw_lines = [line.strip() for line in lyrics.splitlines() if line.strip()]
        keys = tuple(line_rhyme_key(line) for line in raw_lines)
        labels = label_rhyme_scheme(keys)
        lines = tuple(
            SongLineSpec(
                index=index,
                source_text=text,
                syllable_count=count_syllables(text),
                stress_pattern=stress_pattern(text),
                rhyme_key=keys[index],
                rhyme_label=labels[index],
            )
            for index, text in enumerate(raw_lines)
        )
        return SongSpec(
            title=title,
            topic=topic,
            lines=lines,
            learning_objectives=learning_objectives,
        )
