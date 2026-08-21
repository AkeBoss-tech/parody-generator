# Modernization implementation plan

## Product goal

Create an authoring and practice system with two linked loops:

1. **Parody loop:** turn source lyrics/melody plus a math or science brief into factual, singable,
   original parody lyrics.
2. **Singer loop:** let the user record those lyrics, compare raw and conservatively corrected
   versions of their own voice, and receive measurable practice guidance.

The source song is a constraint reference, not training data to redistribute. Voice rendering is
limited to the user, documented consenting participants, licensed libraries, or public-domain
assets.

## Design principles

- Separate content planning from surface lyric writing.
- Represent musical constraints explicitly instead of hiding them in prompts.
- Let models propose; let deterministic code measure and select.
- Optimize globally for story/factual progression and locally for singability.
- Keep text generation, music analysis, synthesis, and voice conversion behind replaceable
  interfaces.
- Compare “raw you” and “corrected you”; do not imply that a synthetic result proves a technique is
  physically safe to reproduce.
- Record consent/license provenance and fail closed before voice rendering.

## Delivered foundation (v0.2)

| Area | Implementation | Acceptance check |
|---|---|---|
| Song IR | Per-line syllables, stress, rhyme key/label, section and keywords | JSON output from `analyze` |
| Prosody | Optional CMU phones plus offline heuristic | Unit tests run without model downloads |
| Verification | Weighted syllable/stress/rhyme/topic/fluency score | Violations identify repair targets |
| Agents | Planner, independent lyricists, critic, repair, selector | Multiple providers can compete per line |
| Model seam | `CandidateProvider` and structured prompt/schema builder | No vendor SDK in the core |
| Singing metrics | F0-to-target cents, accuracy, stability and coverage | Synthetic pitch-track tests |
| Voice safety | Authorization type, subject, evidence and impersonation scope | Missing/mismatched authority is rejected |
| Delivery | Package, CLI, tests and CI | Clean install and `pytest` pass |

## Phase 1 — melody-aware lyric constraints

**Purpose:** upgrade from line-level meter to note/syllable slots.

- Import MIDI/MusicXML and a simple manually corrected note grid.
- Add note onset, duration, beat strength, melisma group, rest, phrase, and vowel-sustain fields to
  the song IR.
- Align lyric syllables to notes; expose uncertain alignments for manual correction.
- Score stressed syllables against metrical/note prominence and penalize consonants on long notes.
- Detect rhyme from the final stressed vowel and preserve repeated refrain shapes.

**Acceptance criteria**

- A fixture with pickups, rests, and one melisma round-trips through the IR.
- Alignment errors are visible rather than silently guessed.
- Candidate scoring distinguishes equal-syllable lines with good versus bad beat stress.

## Phase 2 — production language-model ensemble

**Purpose:** produce coherent, factual candidates while satisfying the song IR.

- Add adapters for selected hosted and local models using structured JSON output.
- Planner produces section-level narrative, concept order, facts, terminology, and setup/payoff
  opportunities.
- Run distinct lyricist roles (educator, comic, phonetic fitter) independently for diversity.
- Add a factuality critic grounded only in the supplied lesson brief.
- Add constrained repair operations: swap ending, compress/expand syllables, move stress, preserve
  meaning, and replace terminology.
- Use beam/search over line alternatives so repeated rhymes and narrative progression are optimized
  across a section, not greedily line by line.
- Persist prompts, candidates, metric breakdowns, model/version, latency, and user choice for
  evaluation.

**Acceptance criteria**

- Every selected line has a deterministic score and traceable candidate history.
- Factual claims cite a span of the supplied learning brief.
- The system can regenerate one failed constraint without rewriting approved lines.
- Provider contract tests run with recorded responses; CI needs no paid API key.

## Phase 3 — authoring workbench

**Purpose:** keep the human songwriter in control.

- Split view: source structure, parody draft, per-syllable/note alignment, and candidate alternatives.
- Lock approved words/lines, set rhyme anchors, edit pronunciations, and mark intentional slant
  rhymes.
- Heatmap constraint violations and audition timing with a neutral/licensed guide voice.
- Version projects and export plain lyrics, JSON song spec, MIDI/MusicXML timing, and render jobs.

**Acceptance criteria**

- A user can correct a pronunciation or alignment and rescore without regenerating.
- Locked text survives all repair operations.
- Exported projects are reproducible and contain no secrets or third-party voice checkpoints.

## Phase 4 — corrected-you singing coach

**Purpose:** turn the user's performance into useful, attributable practice feedback.

- Record a dry vocal and ingest MIDI/note targets.
- Extract F0, voiced/unvoiced probability, loudness, breath/noise cues, and phoneme timing.
- Align lyrics/phonemes and notes; segment note attack, sustain, vibrato, and release.
- Produce three synchronized tracks: raw user, conservative corrected user, and an optional licensed
  expert interpretation.
- Measure pitch center, approach/settling, stability, vibrato rate/extent/onset, consonant timing,
  duration/release, dynamics, diction, breath planning, and register transitions.
- Turn the largest measurable gaps into short exercises; track progress by phrase across sessions.

**Acceptance criteria**

- Corrections preserve the user's timbre and can be disabled per dimension.
- Feedback links to an audible phrase and a metric, not vague model judgment.
- The default correction range is conservative and warns against practicing through strain or pain.
- Evaluation includes multiple genders, ranges, languages, microphones, and room conditions.

## Phase 5 — authorized synthesis and conversion

**Purpose:** audition the composition without enabling unlicensed identity cloning.

- Add score-conditioned singing-synthesis jobs for neutral/licensed voices.
- Add self-voice/digital-twin training with explicit enrollment, deletion, access control, and
  provenance.
- Add consented singing-voice conversion for guide performances.
- Separate controllable identity/timbre from interpretation parameters when the selected model
  supports it.
- Watermark/label synthetic exports and carry voice-asset authorization into every render manifest.

**Acceptance criteria**

- Rendering cannot start without a validated `VoiceAsset` authorization record.
- Deleting a self-voice asset removes checkpoints, indexes, cached renders, and derived embeddings.
- No repository fixture, example, or documentation links to unofficial celebrity checkpoints.
- Red-team tests cover identity mismatch, missing evidence, prompt injection, and asset substitution.

## Evaluation plan

Use a held-out set of song sections and learning briefs. Human raters should not see model identity.

| Dimension | Automatic measure | Human measure |
|---|---|---|
| Meter | syllable and beat-stress match | singability without forced diction |
| Rhyme | phone-tail similarity | naturalness and expectation |
| Content | terminology coverage and grounded claims | educational correctness |
| Coherence | repeated-entity and plan coverage | narrative progression |
| Humor | diversity/setup-payoff annotations | funniness without factual loss |
| Coaching | pitch/timing/vibrato error reduction | usefulness and vocal comfort |
| Identity | embedding similarity only for authorized subject | perceived self-identity preservation |

Track both the verifier score and user selection rate. A metric that rises while users repeatedly
choose lower-scored lines needs recalibration.

## Suggested pull-request sequence

1. `modernized` foundation (this branch).
2. MIDI/MusicXML song IR and alignment fixtures.
3. First structured-output LLM adapter plus recorded contract tests.
4. Section-level search and factual grounding.
5. Workbench API/UI.
6. F0/phoneme extraction and corrected-you prototype.
7. Authorized synthesis worker and provenance/deletion controls.
