from gifhoard.downloads.filenames import filename_for
from gifhoard.favorites import FavoriteGif, GifFormat


def gif(src: str, gif_format: GifFormat = GifFormat.IMAGE) -> FavoriteGif:
    return FavoriteGif(url=src, src=src, format=gif_format, order=0)


def test_same_basename_on_different_urls_does_not_collide():
    first = filename_for(gif("https://media.tenor.com/AAA/tenor.gif"))
    second = filename_for(gif("https://media.tenor.com/BBB/tenor.gif"))

    assert first != second
    assert first.startswith("tenor-") and first.endswith(".gif")


def test_name_is_stable_when_signature_changes():
    signed = "https://media.discordapp.net/attachments/1/2/cat.gif?ex=aa&hm=bb"
    resigned = "https://media.discordapp.net/attachments/1/2/cat.gif?ex=cc&hm=dd"

    assert filename_for(gif(signed)) == filename_for(gif(resigned))


def test_missing_extension_uses_format():
    assert filename_for(gif("https://cdn.example/clip", GifFormat.VIDEO)).endswith(".mp4")


def test_unsafe_characters_are_replaced():
    name = filename_for(gif("https://cdn.example/a%3Ab%2A.gif"))

    assert ":" not in name and "*" not in name
