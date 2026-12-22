"""A quiet grayscale theme. Colour is reserved for state: done, warning, error."""

from textual.theme import Theme

MONO = Theme(
    name="gifhoard-mono",
    dark=True,
    primary="#a1a1a1",
    secondary="#737373",
    accent="#d4d4d4",
    foreground="#d4d4d4",
    background="#0a0a0a",
    surface="#111111",
    panel="#171717",
    boost="#1f1f1f",
    success="#8fa88f",
    warning="#b8a77a",
    error="#b07a7a",
)
