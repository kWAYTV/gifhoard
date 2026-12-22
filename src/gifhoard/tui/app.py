"""The Textual application shell: theme, global keys and the first screen."""

from typing import ClassVar

from textual.app import App
from textual.binding import BindingType

from gifhoard.tui.theme import MONO
from gifhoard.tui.token_screen import TokenScreen


class GifhoardApp(App):
    TITLE = "gifhoard"
    CSS_PATH = "app.tcss"
    ENABLE_COMMAND_PALETTE = False
    BINDINGS: ClassVar[list[BindingType]] = [("q", "quit", "Quit")]

    def on_mount(self) -> None:
        self.register_theme(MONO)
        self.theme = MONO.name
        self.push_screen(TokenScreen())
