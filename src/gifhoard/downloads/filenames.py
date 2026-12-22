"""Turn a media URL into a stable, collision-free filename.

Tenor serves most favourites as `.../<id>/tenor.gif`, so the bare basename collides.
Appending a short hash of the URL keeps names unique and stable across runs, which
is what lets re-runs skip files that are already on disk.
"""

import hashlib
import re
from pathlib import PurePosixPath
from urllib.parse import unquote, urlsplit

from gifhoard.favorites import FavoriteGif, GifFormat

FALLBACK_EXTENSION = {GifFormat.VIDEO: ".mp4", GifFormat.IMAGE: ".gif", GifFormat.NONE: ".gif"}
UNSAFE_CHARACTERS = re.compile(r'[<>:"/\\|?*\x00-\x1f]+')
MAX_STEM_LENGTH = 80
HASH_LENGTH = 10


def filename_for(gif: FavoriteGif) -> str:
    path = PurePosixPath(unquote(urlsplit(gif.src).path))
    stem = _clean(path.stem) or "media"
    extension = path.suffix.lower() or FALLBACK_EXTENSION[gif.format]
    return f"{stem}-{_short_hash(gif.src)}{extension}"


def _clean(stem: str) -> str:
    return UNSAFE_CHARACTERS.sub("_", stem).strip(" ._")[:MAX_STEM_LENGTH]


def _short_hash(url: str) -> str:
    without_query = url.split("?", 1)[0]
    return hashlib.blake2b(without_query.encode(), digest_size=8).hexdigest()[:HASH_LENGTH]
