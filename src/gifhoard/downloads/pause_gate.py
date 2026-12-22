"""Lets the user pause transfers mid-file, not just between files."""

import asyncio


class PauseGate:
    def __init__(self) -> None:
        self._open = asyncio.Event()
        self._open.set()

    @property
    def paused(self) -> bool:
        return not self._open.is_set()

    def pause(self) -> None:
        self._open.clear()

    def resume(self) -> None:
        self._open.set()

    def toggle(self) -> bool:
        """Flip the state and return True if now paused."""
        if self.paused:
            self.resume()
        else:
            self.pause()
        return self.paused

    async def wait(self) -> None:
        await self._open.wait()
