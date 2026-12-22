from gifhoard.favorites import FavoriteGif, GifFormat, parse_favorite_gifs


def varint(value: int) -> bytes:
    out = bytearray()
    while True:
        byte, value = value & 0x7F, value >> 7
        out.append(byte | (0x80 if value else 0))
        if not value:
            return bytes(out)


def field(number: int, value: int | bytes | str) -> bytes:
    if isinstance(value, int):
        return varint(number << 3) + varint(value)
    raw = value.encode() if isinstance(value, str) else value
    return varint(number << 3 | 2) + varint(len(raw)) + raw


def favorite(url: str, src: str, gif_format: int, order: int) -> bytes:
    details = field(1, gif_format) + field(2, src) + field(3, 498) + field(5, order)
    return field(1, field(1, url) + field(2, details))


def settings(*entries: bytes) -> bytes:
    versions = field(1, field(1, 7))
    return versions + field(2, b"".join(entries) + field(2, 1))


TENOR_A = ("https://tenor.com/view/a", "https://media.tenor.com/a/tenor.gif")
TENOR_B = ("https://tenor.com/view/b", "https://media.tenor.com/b/tenor.mp4")


def test_parses_favourites_sorted_by_order():
    blob = settings(favorite(*TENOR_B, 2, 9), favorite(*TENOR_A, 1, 3))

    assert parse_favorite_gifs(blob) == [
        FavoriteGif(*TENOR_A, GifFormat.IMAGE, 3),
        FavoriteGif(*TENOR_B, GifFormat.VIDEO, 9),
    ]


def test_deduplicates_sources_that_only_differ_by_signature():
    blob = settings(
        favorite("k1", "https://media.discordapp.net/a/x.gif?ex=1", 1, 1),
        favorite("k2", "https://media.discordapp.net/a/x.gif?ex=2", 1, 2),
    )

    assert len(parse_favorite_gifs(blob)) == 1


def test_falls_back_to_key_when_src_missing():
    entry = field(1, field(1, "https://cdn.example/x.gif") + field(2, field(5, 1)))
    [gif] = parse_favorite_gifs(settings(entry))

    assert gif.src == "https://cdn.example/x.gif"


def test_empty_settings_yield_nothing():
    assert parse_favorite_gifs(b"") == []
