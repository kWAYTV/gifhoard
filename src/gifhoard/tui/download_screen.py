"""Step 4: run the download and show live progress."""

from typing import ClassVar

import httpx
from rich.text import Text
from textual import work
from textual.app import ComposeResult
from textual.binding import BindingType
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import ProgressBar, RichLog, Static

from gifhoard.downloads import DownloadPlan, Journal, Outcome, PauseGate, Status, Tally, run_session
from gifhoard.favorites import InvalidTokenError, SettingsFetchError
from gifhoard.tui.step_heading import StepHeading
from gifhoard.tui.theme import MONO

LOG_LINES_SHOWN = 500
OUTCOME_STYLE = {
    Status.SAVED: MONO.secondary,
    Status.SKIPPED: "#525252",
    Status.FAILED: MONO.error,
}


class DownloadScreen(Screen):
    BINDINGS: ClassVar[list[BindingType]] = [
        ("space", "toggle_pause", "Pause"),
        ("c", "cancel", "Cancel"),
    ]

    def __init__(self, plan: DownloadPlan) -> None:
        super().__init__()
        self.plan = plan
        self.gate = PauseGate()
        self.tally = Tally()
        self.journal = Journal(plan.folder)
        self.finished = False

    def compose(self) -> ComposeResult:
        with Vertical(classes="step wide"):
            yield StepHeading(4, "download", str(self.plan.folder))
            yield Static("fetching favourites…", id="status")
            yield ProgressBar(id="progress", show_eta=False)
            yield RichLog(id="log", max_lines=LOG_LINES_SHOWN, wrap=False)
            yield Static("space pause · c cancel · q quit", classes="keys")

    def on_mount(self) -> None:
        self.download()

    def on_unmount(self) -> None:
        self.journal.close()

    @work(exclusive=True)
    async def download(self) -> None:
        try:
            await run_session(
                self.plan, gate=self.gate, on_found=self.found, on_outcome=self.record
            )
        except* InvalidTokenError:
            self.finish("Discord rejected the token.")
        except* (SettingsFetchError, httpx.HTTPError, OSError) as group:
            self.finish(f"error: {group.exceptions[0]}")
        else:
            self.finish(self.summary())

    def found(self, count: int) -> None:
        self.query_one(ProgressBar).update(total=count)
        self.journal.write(f"found {count} favourites, {self.plan.concurrency} at a time")
        self.set_status(f"{count} favourites · {self.plan.concurrency} at a time")

    def record(self, outcome: Outcome) -> None:
        self.tally.record(outcome)
        self.query_one(ProgressBar).advance()
        self.query_one(RichLog).write(Text(outcome.describe(), OUTCOME_STYLE[outcome.status]))
        self.journal.write(outcome.describe())

    def summary(self) -> str:
        t = self.tally
        return f"done · {t.saved} saved · {t.skipped} already there · {t.failed} failed"

    def finish(self, message: str) -> None:
        self.finished = True
        self.journal.write(message)
        self.set_status(message)
        self.query_one(".keys", Static).update("q quit")

    def set_status(self, message: str) -> None:
        self.query_one("#status", Static).update(message)

    def action_toggle_pause(self) -> None:
        if self.finished:
            return
        paused = self.gate.toggle()
        self.set_status("paused" if paused else f"{self.tally.done} done · resumed")

    def action_cancel(self) -> None:
        if self.finished:
            return
        self.workers.cancel_all()
        self.gate.resume()
        self.finish(f"cancelled after {self.tally.done} files")
