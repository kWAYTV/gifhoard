"""What the user asked us to download, and where."""

from dataclasses import dataclass
from pathlib import Path

MIN_CONCURRENCY = 1
MAX_CONCURRENCY = 32
DEFAULT_CONCURRENCY = 8
DEFAULT_FOLDER = Path("discord_media")


@dataclass(frozen=True, slots=True)
class DownloadPlan:
    token: str
    folder: Path
    concurrency: int = DEFAULT_CONCURRENCY

    def __post_init__(self) -> None:
        if not MIN_CONCURRENCY <= self.concurrency <= MAX_CONCURRENCY:
            raise ValueError(f"Concurrency must be between {MIN_CONCURRENCY} and {MAX_CONCURRENCY}")
