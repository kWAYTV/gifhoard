"""Append-only log file written next to the downloads.

The file stays open for the whole run (the original reopened it for every line).
"""

from datetime import datetime
from pathlib import Path
from types import TracebackType
from typing import Self

JOURNAL_FILENAME = "download_log.txt"


class Journal:
    def __init__(self, folder: Path) -> None:
        self.path = folder / JOURNAL_FILENAME
        self._file = self.path.open("a", encoding="utf-8", buffering=1)

    def write(self, message: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._file.write(f"[{timestamp}] {message}\n")

    def close(self) -> None:
        self._file.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()
