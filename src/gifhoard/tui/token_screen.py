"""Step 1: ask for the Discord token."""

import webbrowser
from typing import ClassVar

from textual import on
from textual.app import ComposeResult
from textual.binding import BindingType
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Input, Static

from gifhoard.tui.folder_screen import FolderScreen
from gifhoard.tui.step_heading import StepHeading

TOKEN_GUIDE_URL = "https://www.androidauthority.com/get-discord-token-3149920/"


class TokenScreen(Screen):
    BINDINGS: ClassVar[list[BindingType]] = [("escape", "app.quit", "Quit")]

    def compose(self) -> ComposeResult:
        with Vertical(classes="step"):
            yield StepHeading(1, "token", "Paste your Discord token. It is only sent to Discord.")
            yield Input(id="token", password=True, placeholder="token", compact=True)
            with Horizontal(classes="actions"):
                yield Button("continue", id="continue", compact=True)
                yield Button("how to get it", id="guide", compact=True)
            yield Static("enter continue · esc quit", classes="keys")

    @on(Input.Submitted, "#token")
    @on(Button.Pressed, "#continue")
    def submit(self) -> None:
        token = self.query_one("#token", Input).value.strip()
        if not token:
            self.notify("Enter a token first", severity="warning")
            return
        self.app.push_screen(FolderScreen(token))

    @on(Button.Pressed, "#guide")
    def open_guide(self) -> None:
        webbrowser.open(TOKEN_GUIDE_URL)
