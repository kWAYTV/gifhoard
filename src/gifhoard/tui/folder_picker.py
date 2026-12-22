"""Native folder dialog, run off the event loop so the TUI stays responsive."""

import asyncio
from pathlib import Path


async def pick_folder() -> Path | None:
    return await asyncio.to_thread(_ask_directory)


def _ask_directory() -> Path | None:
    import tkinter
    from tkinter import filedialog

    root = tkinter.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        chosen = filedialog.askdirectory(parent=root)
    finally:
        root.destroy()
    return Path(chosen) if chosen else None
