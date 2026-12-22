"""Console entry point (`uv run gifhoard`)."""

from gifhoard.tui.app import GifhoardApp


def run() -> None:
    GifhoardApp().run()
