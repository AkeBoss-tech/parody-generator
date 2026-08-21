from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

from .agents import LyricistAgent
from .analysis import SongAnalyzer
from .domain import CandidateLine
from .pipeline import ParodyPipeline
from .providers import RuleBasedDemoProvider
from .scoring import ConstraintScorer


def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def analyze(args: argparse.Namespace) -> int:
    spec = SongAnalyzer().analyze(
        _read(args.lyrics),
        topic=args.topic,
        title=args.title,
        learning_objectives=tuple(args.objective),
    )
    print(json.dumps(spec.to_dict(), indent=2))
    return 0


def score(args: argparse.Namespace) -> int:
    source = SongAnalyzer().analyze(_read(args.original), topic=args.topic)
    candidates = [line.strip() for line in _read(args.candidate).splitlines() if line.strip()]
    if len(candidates) != len(source.lines):
        raise SystemExit("original and candidate files must contain the same number of non-empty lines")
    scorer = ConstraintScorer()
    payload = []
    for target, text in zip(source.lines, candidates):
        if args.keyword:
            target = replace(target, required_keywords=tuple(args.keyword))
        result = scorer.score(CandidateLine(text, target.index, "file"), target)
        payload.append({"line": target.index, "text": text, "score": result.to_dict()})
    print(json.dumps(payload, indent=2))
    return 0


def demo(args: argparse.Namespace) -> int:
    song = SongAnalyzer().analyze(
        _read(args.lyrics),
        topic=args.topic,
        title=args.title,
        learning_objectives=tuple(args.objective),
    )
    provider = RuleBasedDemoProvider()
    pipeline = ParodyPipeline(
        [
            LyricistAgent("educator", "precise science educator", provider),
            LyricistAgent("comedian", "playful but accurate comedian", provider),
        ]
    )
    results = pipeline.run(song)
    print("\n".join(result.selected.candidate.text for result in results))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="parody-generator")
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser("analyze", help="extract song constraints as JSON")
    analyze_parser.add_argument("lyrics")
    analyze_parser.add_argument("--topic", required=True)
    analyze_parser.add_argument("--title", default="Untitled parody")
    analyze_parser.add_argument("--objective", action="append", default=[])
    analyze_parser.set_defaults(handler=analyze)

    score_parser = subparsers.add_parser("score", help="score candidate lyrics against a source")
    score_parser.add_argument("original")
    score_parser.add_argument("candidate")
    score_parser.add_argument("--topic", required=True)
    score_parser.add_argument("--keyword", action="append", default=[])
    score_parser.set_defaults(handler=score)

    demo_parser = subparsers.add_parser("demo", help="run the offline pipeline smoke test")
    demo_parser.add_argument("lyrics")
    demo_parser.add_argument("--topic", required=True)
    demo_parser.add_argument("--title", default="Untitled parody")
    demo_parser.add_argument("--objective", action="append", default=[])
    demo_parser.set_defaults(handler=demo)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
