"""Modern constraint-first parody generation toolkit."""

from .analysis import SongAnalyzer
from .domain import CandidateLine, LineScore, SongLineSpec, SongSpec
from .pipeline import ParodyPipeline

__all__ = [
    "CandidateLine",
    "LineScore",
    "ParodyPipeline",
    "SongAnalyzer",
    "SongLineSpec",
    "SongSpec",
]

__version__ = "0.2.0"
