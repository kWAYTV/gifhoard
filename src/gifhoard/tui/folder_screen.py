"""Step 2: choose where to save the media."""

from pathlib import Path
from typing import ClassVar

from textual import on, work
from textual.app import ComposeResult
from textual.binding import BindingType
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Input, Static

from gifhoard.downloads import DEFAULT_FOLDER
from gifhoard.tui.folder_picker import pick_folder
from gifhoard.tui.settings_screen import SettingsScreen
from gifhoard.tui.step_heading import StepHeading


class FolderScreen(Screen):
    BINDINGS: ClassVar[list[BindingType]] = [("escape", "app.pop_screen", "Back")]

    def __init__(self, token: str) -> None:
        super().__init__()
        self.token = token

    def compose(self) -> ComposeResult:
        with Vertical(classes="step"):
            yield StepHeading(2, "folder", f"Where to save. Empty means ./{DEFAULT_FOLDER}")
            yield Input(id="folder", placeholder=str(DEFAULT_FOLDER), compact=True)
            with Horizontal(classes="actions"):
                yield Button("continue", id="continue", compact=True)
                yield Button("browse", id="browse", compact=True)
            yield Static("enter continue · esc back", classes="keys")

    @on(Input.Submitted, "#folder")
    @on(Button.Pressed, "#continue")
    def submit(self) -> None:
        folder = Path(self.query_one("#folder", Input).value.strip() or DEFAULT_FOLDER)
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            self.notify(f"Cannot use that folder: {error}", severity="error")
            return
        self.app.push_screen(SettingsScreen(self.token, folder.resolve()))

    @on(Button.Pressed, "#browse")
    @work(exclusive=True)
    async def browse(self) -> None:
        if folder := await pick_folder():
            self.query_one("#folder", Input).value = str(folder)
