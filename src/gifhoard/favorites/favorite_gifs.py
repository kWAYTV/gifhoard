"""Decode the favourite GIFs out of Discord's frecency settings protobuf.

Schema (discord-protos, FrecencyUserSettings):
    FrecencyUserSettings.favorite_gifs = 2  -> FavoriteGIFs
    FavoriteGIFs.gifs = 1                   -> map<string url, FavoriteGIF>
    FavoriteGIF: format = 1, src = 2, width = 3, height = 4, order = 5
"""

from collections.abc import Iterator
from dataclasses import dataclass
from enum import IntEnum

from gifhoard.favorites.protobuf_wire import LENGTH_DELIMITED, VARINT, Field, iter_fields

FAVORITE_GIFS_FIELD = 2
GIFS_MAP_FIELD = 1
MAP_KEY_FIELD = 1
MAP_VALUE_FIELD = 2
GIF_FORMAT_FIELD = 1
GIF_SRC_FIELD = 2
GIF_ORDER_FIELD = 5


class GifFormat(IntEnum):
    NONE = 0
    IMAGE = 1
    VIDEO = 2


@dataclass(frozen=True, slots=True)
class FavoriteGif:
    url: str
    src: str
    format: GifFormat
    order: int


def parse_favorite_gifs(settings: bytes) -> list[FavoriteGif]:
    """Return favourites in the order Discord shows them, one per media file.

    Discord re-signs CDN links (`?ex=...`), so sources are compared without the query.
    """
    gifs = {gif.src.split("?", 1)[0]: gif for gif in _iter_gifs(settings) if gif.src}
    return sorted(gifs.values(), key=lambda gif: gif.order)


def _iter_gifs(settings: bytes) -> Iterator[FavoriteGif]:
    for container in _submessages(settings, FAVORITE_GIFS_FIELD):
        for entry in _submessages(container, GIFS_MAP_FIELD):
            yield _parse_map_entry(entry)


def _parse_map_entry(entry: bytes) -> FavoriteGif:
    url, details = "", b""
    for field in iter_fields(entry):
        if field.number == MAP_KEY_FIELD and field.wire_type == LENGTH_DELIMITED:
            url = _text(field)
        elif field.number == MAP_VALUE_FIELD and field.wire_type == LENGTH_DELIMITED:
            details = field.value
    return _parse_gif(url, details)


def _parse_gif(url: str, details: bytes) -> FavoriteGif:
    gif_format, src, order = GifFormat.NONE, "", 0
    for field in iter_fields(details):
        if field.number == GIF_FORMAT_FIELD and field.wire_type == VARINT:
            gif_format = _gif_format(field.value)
        elif field.number == GIF_SRC_FIELD and field.wire_type == LENGTH_DELIMITED:
            src = _text(field)
        elif field.number == GIF_ORDER_FIELD and field.wire_type == VARINT:
            order = field.value
    return FavoriteGif(url=url, src=src or url, format=gif_format, order=order)


def _submessages(data: bytes, number: int) -> Iterator[bytes]:
    for field in iter_fields(data):
        if field.number == number and field.wire_type == LENGTH_DELIMITED:
            yield field.value


def _text(field: Field) -> str:
    return field.value.decode("utf-8", errors="replace")


def _gif_format(value: int) -> GifFormat:
    try:
        return GifFormat(value)
    except ValueError:
        return GifFormat.NONE
