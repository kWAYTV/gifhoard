"""The small `gifhoard · 2/4 folder` line at the top of each step."""

from textual.widgets import Static

TOTAL_STEPS = 4


class StepHeading(Static):
    def __init__(self, step: int, name: str, hint: str) -> None:
        super().__init__(
            f"[b]gifhoard[/b] [dim]· {step}/{TOTAL_STEPS} {name}[/dim]\n\n[dim]{hint}[/dim]"
        )
