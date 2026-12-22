"""One full run: fetch favourites from Discord, then download them all."""

from collections.abc import Callable

import httpx

from gifhoard.downloads.batch import OutcomeHandler, download_all
from gifhoard.downloads.pause_gate import PauseGate
from gifhoard.downloads.plan import DownloadPlan
from gifhoard.favorites import fetch_frecency_settings, parse_favorite_gifs

FoundHandler = Callable[[int], None]


def open_client(concurrency: int) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        follow_redirects=True,
        timeout=httpx.Timeout(30.0, connect=10.0),
        limits=httpx.Limits(max_connections=concurrency, max_keepalive_connections=concurrency),
    )


async def run_session(
    plan: DownloadPlan,
    *,
    gate: PauseGate,
    on_found: FoundHandler,
    on_outcome: OutcomeHandler,
) -> None:
    plan.folder.mkdir(parents=True, exist_ok=True)
    async with open_client(plan.concurrency) as client:
        settings = await fetch_frecency_settings(client, plan.token)
        gifs = parse_favorite_gifs(settings)
        on_found(len(gifs))
        await download_all(
            client,
            gifs,
            plan.folder,
            concurrency=plan.concurrency,
            gate=gate,
            on_outcome=on_outcome,
        )
