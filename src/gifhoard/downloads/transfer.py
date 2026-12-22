"""Download a single favourite to disk.

Streams to a `.part` file and renames on success, so an interrupted run never
leaves a truncated file that a later run would mistake for a finished one.
"""

import asyncio
from pathlib import Path

import httpx

from gifhoard.downloads.filenames import filename_for
from gifhoard.downloads.outcomes import Outcome, Status
from gifhoard.downloads.pause_gate import PauseGate
from gifhoard.favorites import FavoriteGif

CHUNK_SIZE = 64 * 1024
MAX_ATTEMPTS = 4
RETRYABLE_STATUS = {408, 425, 429, 500, 502, 503, 504}


async def download_one(
    client: httpx.AsyncClient, gif: FavoriteGif, folder: Path, gate: PauseGate
) -> Outcome:
    filename = filename_for(gif)
    target = folder / filename
    if target.exists():
        return Outcome(filename, Status.SKIPPED)

    for attempt in range(1, MAX_ATTEMPTS + 1):
        await gate.wait()
        try:
            await _stream_to(client, gif.src, target, gate)
            return Outcome(filename, Status.SAVED)
        except httpx.HTTPStatusError as error:
            status = error.response.status_code
            if status not in RETRYABLE_STATUS or attempt == MAX_ATTEMPTS:
                return Outcome(filename, Status.FAILED, f"HTTP {status}")
            await asyncio.sleep(_retry_delay(error.response, attempt))
        except httpx.TransportError as error:
            if attempt == MAX_ATTEMPTS:
                return Outcome(filename, Status.FAILED, type(error).__name__)
            await asyncio.sleep(_backoff(attempt))
    raise AssertionError("unreachable")


async def _stream_to(client: httpx.AsyncClient, url: str, target: Path, gate: PauseGate) -> None:
    partial = target.with_name(target.name + ".part")
    try:
        async with client.stream("GET", url) as response:
            response.raise_for_status()
            with partial.open("wb") as file:
                async for chunk in response.aiter_bytes(CHUNK_SIZE):
                    await gate.wait()
                    file.write(chunk)
        partial.replace(target)
    finally:
        partial.unlink(missing_ok=True)


def _retry_delay(response: httpx.Response, attempt: int) -> float:
    retry_after = response.headers.get("Retry-After", "")
    try:
        return min(float(retry_after), 30.0)
    except ValueError:
        return _backoff(attempt)


def _backoff(attempt: int) -> float:
    return 0.5 * 2**attempt
