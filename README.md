# Parody Generator — modernized

A constraint-first system for writing educational parody lyrics and, eventually, coaching a
singer using a consented digital version of their own voice.

The original 2023 prototype had the right central insight: a lyric is not good enough merely
because a language model produced it. It must pass musical constraints. The prototype counted
syllables with CMUdict, grouped topic words by syllable count, tested rhymes, and sampled GPT-2 or
XLNet candidates. This branch keeps that idea while replacing the notebook/script pipeline with a
tested, model-independent architecture.

## What works on this branch

- Song intermediate representation: syllable count, lexical stress contour, rhyme key, rhyme
  scheme, section, and topic constraints per line.
- Optional CMU pronunciation support with a deterministic offline fallback.
- Weighted candidate scoring with actionable constraint violations.
- Multi-agent orchestration: global content planner, independent lyricists, deterministic critic,
  selector, and optional repair pass.
- Provider-neutral prompt and JSON schema builder, so an LLM SDK is an adapter rather than a core
  dependency.
- Singing-practice assessment over an extracted pitch/F0 track: pitch accuracy, cents error,
  stability, voiced coverage, and coaching cues.
- Fail-closed authorization metadata for self, consented, licensed, or public-domain voice assets.
- CLI, tests, CI, and an implementation roadmap.

The offline demo provider exists only to exercise the pipeline. Connect a capable current model by
implementing `CandidateProvider`; production lyric quality is not expected from the demo.

## Quick start

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev,pronunciation]'

parody-generator analyze files/lyrics/Havana.txt \
  --topic calculus \
  --objective "Teach the product rule"

parody-generator score files/lyrics/Havana.txt candidate.txt --topic calculus
pytest
```

The package can run without the pronunciation extra. Installing it improves English syllable,
stress, and rhyme analysis.

## Architecture

```mermaid
flowchart TD
    A["Lyrics + optional melody"] --> B["Song specification"]
    B --> C["Content planner"]
    C --> D["Independent lyricists"]
    D --> E["Deterministic verifier"]
    E --> F{"Pass threshold?"}
    F -- No --> G["Repair agent"]
    G --> E
    F -- Yes --> H["Selected lyrics"]
    H --> I["Authorized singing renderer"]
    I --> J["Raw / corrected-you comparison"]
```

The verifier—not the language model—owns hard measurements. This avoids trusting a model's claim
that a line has the right syllable count or rhyme.

## Voice and singing boundary

The intended coaching product is “professionally corrected you,” not an unauthorized clone of a
famous singer. A reference performance may be converted into abstract interpretation targets such
as onset softness, pitch approach, vibrato onset/rate/extent, dynamics, and releases. Rendering a
recognizable identity requires documented consent or a license.

TTS followed by autotune is not the synthesis path. TTS supplies speech timing and short spoken
vowels; pitch correction changes fundamental frequency but cannot reconstruct note durations,
consonant placement, registers, breaths, portamento, or expressive vibrato. The roadmap therefore
uses score-conditioned singing synthesis or a human guide vocal, followed by conservative
correction and only then authorized voice conversion.

See [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) for milestones and acceptance
criteria.

## Legacy code

The original `util/` experiments remain on this branch for provenance. New code lives under
`src/parody_generator/`; it does not import the heavyweight GPT-2/XLNet scripts or perform downloads
at import time.
