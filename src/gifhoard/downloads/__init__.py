"""Saving favourites to disk."""

from gifhoard.downloads.journal import Journal
from gifhoard.downloads.outcomes import Outcome, Status, Tally
from gifhoard.downloads.pause_gate import PauseGate
from gifhoard.downloads.plan import (
    DEFAULT_CONCURRENCY,
    DEFAULT_FOLDER,
    MAX_CONCURRENCY,
    MIN_CONCURRENCY,
    DownloadPlan,
)
from gifhoard.downloads.session import run_session

__all__ = [
    "DEFAULT_CONCURRENCY",
    "DEFAULT_FOLDER",
    "MAX_CONCURRENCY",
    "MIN_CONCURRENCY",
    "DownloadPlan",
    "Journal",
    "Outcome",
    "PauseGate",
    "Status",
    "Tally",
    "run_session",
]
