import httpx
import respx

from gifhoard.downloads import Outcome, PauseGate, Status
from gifhoard.downloads.batch import download_all
from gifhoard.downloads.filenames import filename_for
from gifhoard.favorites import FavoriteGif, GifFormat


def gif(src: str) -> FavoriteGif:
    return FavoriteGif(url=src, src=src, format=GifFormat.IMAGE, order=0)


async def run(gifs: list[FavoriteGif], folder) -> list[Outcome]:
    outcomes: list[Outcome] = []
    async with httpx.AsyncClient() as client:
        await download_all(
            client, gifs, folder, concurrency=4, gate=PauseGate(), on_outcome=outcomes.append
        )
    return outcomes


@respx.mock
async def test_saves_skips_and_fails(tmp_path):
    ok, existing, missing = (gif(f"https://cdn.test/{n}.gif") for n in ("ok", "old", "gone"))
    respx.get(ok.src).respond(200, content=b"GIF89a")
    respx.get(missing.src).respond(404)
    (tmp_path / filename_for(existing)).write_bytes(b"cached")

    outcomes = await run([ok, existing, missing], tmp_path)

    by_status = {outcome.status for outcome in outcomes}
    assert by_status == {Status.SAVED, Status.SKIPPED, Status.FAILED}
    assert (tmp_path / filename_for(ok)).read_bytes() == b"GIF89a"
    assert not list(tmp_path.glob("*.part"))


@respx.mock
async def test_retries_transient_errors(tmp_path, monkeypatch):
    monkeypatch.setattr("gifhoard.downloads.transfer._backoff", lambda attempt: 0)
    flaky = gif("https://cdn.test/flaky.gif")
    respx.get(flaky.src).mock(
        side_effect=[httpx.Response(503, headers={"Retry-After": "0"}), httpx.Response(200)]
    )

    [outcome] = await run([flaky], tmp_path)

    assert outcome.status is Status.SAVED
