"""Reading a user's favourite GIFs from Discord."""

from gifhoard.favorites.favorite_gifs import FavoriteGif, GifFormat, parse_favorite_gifs
from gifhoard.favorites.settings_client import (
    InvalidTokenError,
    SettingsFetchError,
    fetch_frecency_settings,
)

__all__ = [
    "FavoriteGif",
    "GifFormat",
    "InvalidTokenError",
    "SettingsFetchError",
    "fetch_frecency_settings",
    "parse_favorite_gifs",
]
