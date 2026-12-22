"""Step 3: choose how many downloads run at once."""

from pathlib import Path
from typing import ClassVar

from textual import on
from textual.app import ComposeResult
from textual.binding import BindingType
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.validation import Integer
from textual.widgets import Button, Input, Static

from gifhoard.downloads import DEFAULT_CONCURRENCY, MAX_CONCURRENCY, MIN_CONCURRENCY, DownloadPlan
from gifhoard.tui.download_screen import DownloadScreen
from gifhoard.tui.step_heading import StepHeading

RANGE_HINT = f"{MIN_CONCURRENCY}-{MAX_CONCURRENCY}"


class SettingsScreen(Screen):
    BINDINGS: ClassVar[list[BindingType]] = [("escape", "app.pop_screen", "Back")]

    def __init__(self, token: str, folder: Path) -> None:
        super().__init__()
        self.token = token
        self.folder = folder

    def compose(self) -> ComposeResult:
        with Vertical(classes="step"):
            yield StepHeading(3, "parallel", f"How many files to fetch at once ({RANGE_HINT}).")
            yield Input(
                str(DEFAULT_CONCURRENCY),
                id="concurrency",
                type="integer",
                validators=[Integer(minimum=MIN_CONCURRENCY, maximum=MAX_CONCURRENCY)],
                compact=True,
            )
            with Horizontal(classes="actions"):
                yield Button("start", id="start", compact=True)
            yield Static("enter start · esc back", classes="keys")

    @on(Input.Submitted, "#concurrency")
    @on(Button.Pressed, "#start")
    def start(self) -> None:
        field = self.query_one("#concurrency", Input)
        if not field.validate(field.value).is_valid:
            self.notify(f"Pick a number from {RANGE_HINT}", severity="warning")
            return
        plan = DownloadPlan(self.token, self.folder, int(field.value))
        self.app.push_screen(DownloadScreen(plan))
