"""Results reported for each favourite as the batch runs."""

from dataclasses import dataclass
from enum import StrEnum


class Status(StrEnum):
    SAVED = "saved"
    SKIPPED = "exists"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class Outcome:
    filename: str
    status: Status
    detail: str = ""

    def describe(self) -> str:
        suffix = f"  {self.detail}" if self.detail else ""
        return f"{self.status:<7}{self.filename}{suffix}"


@dataclass(slots=True)
class Tally:
    saved: int = 0
    skipped: int = 0
    failed: int = 0

    @property
    def done(self) -> int:
        return self.saved + self.skipped + self.failed

    def record(self, outcome: Outcome) -> None:
        match outcome.status:
            case Status.SAVED:
                self.saved += 1
            case Status.SKIPPED:
                self.skipped += 1
            case Status.FAILED:
                self.failed += 1
