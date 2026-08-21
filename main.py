"""Backward-compatible entry point for the modern package."""

from parody_generator.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
