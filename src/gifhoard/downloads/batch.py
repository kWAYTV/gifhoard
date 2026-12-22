"""Download many favourites with a fixed number of concurrent workers."""

import asyncio
from collections.abc import Callable, Sequence
from pathlib import Path

import httpx

from gifhoard.downloads.outcomes import Outcome
from gifhoard.downloads.pause_gate import PauseGate
from gifhoard.downloads.transfer import download_one
from gifhoard.favorites import FavoriteGif

OutcomeHandler = Callable[[Outcome], None]


async def download_all(
    client: httpx.AsyncClient,
    gifs: Sequence[FavoriteGif],
    folder: Path,
    *,
    concurrency: int,
    gate: PauseGate,
    on_outcome: OutcomeHandler,
) -> None:
    """Workers pull from one shared iterator, so memory stays flat for any list size."""
    pending = iter(gifs)

    async def worker() -> None:
        for gif in pending:
            on_outcome(await download_one(client, gif, folder, gate))

    async with asyncio.TaskGroup() as group:
        for _ in range(min(concurrency, len(gifs))):
            group.create_task(worker())
