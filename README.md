# gifhoard

Back up every GIF and video in your Discord favourites to a local folder.

A small terminal app: paste your token, pick a folder, and it fetches your whole
favourites list in parallel.

## Quick start

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/kWAYTV/gifhoard
cd gifhoard
uv run gifhoard
```

Four steps: **token → folder → parallel downloads → download**.

| key     | action                     |
| ------- | -------------------------- |
| `enter` | continue                   |
| `esc`   | back                       |
| `space` | pause / resume (mid-file)  |
| `c`     | cancel                     |
| `q`     | quit                       |

> Your Discord token grants full access to your account. Treat it like a password.
> gifhoard only sends it to `discord.com`.

## How it works

1. Fetches your frecency settings from `discord.com/api/v9/users/@me/settings-proto/2`.
2. Decodes the protobuf and reads the `favorite_gifs` map directly — no regex
   scraping, so links without a file extension are found too, in Discord's order.
3. Streams each file to `<name>.part`, renaming it on completion, with a fixed
   pool of async workers sharing one connection pool. Transient errors
   (429/5xx/network) are retried with backoff.

Files are named `<name>-<hash>.<ext>`. The hash is taken from the URL without its
signature, so:

- re-runs skip files already on disk,
- Tenor favourites that are all called `tenor.gif` never overwrite each other.

Every run appends to `download_log.txt` in the output folder.

Some favourites will fail with `404`: the media was deleted from Tenor or
Discord's CDN, and nothing can recover it.

## Development

```bash
uv sync
uv run pytest
uv run ruff check . && uv run ruff format .
```

## Layout

Organised by what the code is about, not by framework:

```
src/gifhoard/
  favorites/        reading favourites from Discord
    settings_client.py    fetch the settings blob
    protobuf_wire.py      minimal protobuf wire-format reader
    favorite_gifs.py      decode the favourite GIFs map
  downloads/        saving favourites to disk
    plan.py               token, folder, concurrency
    session.py            one run: fetch, then download
    batch.py              worker pool over the list
    transfer.py           stream one file, retry, .part + rename
    filenames.py          stable, collision-free names
    pause_gate.py         pause between chunks
    outcomes.py           per-file result and tally
    journal.py            download_log.txt writer
  tui/              the four-step terminal wizard
tests/              mirrors src/gifhoard/
```

## Credits

A from-scratch rewrite of the idea behind
[50n50/DFGD](https://github.com/50n50/DFGD).
