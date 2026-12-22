"""Fetch the user's frecency settings (where Discord keeps favourite GIFs)."""

import base64
import binascii

import httpx

FRECENCY_SETTINGS_URL = "https://discord.com/api/v9/users/@me/settings-proto/2"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"


class InvalidTokenError(Exception):
    """Discord rejected the token."""


class SettingsFetchError(Exception):
    """Discord returned something we cannot use."""


async def fetch_frecency_settings(client: httpx.AsyncClient, token: str) -> bytes:
    response = await client.get(
        FRECENCY_SETTINGS_URL,
        headers={"Authorization": token, "User-Agent": USER_AGENT},
    )
    if response.status_code == httpx.codes.UNAUTHORIZED:
        raise InvalidTokenError("Discord rejected the token")
    if response.is_error:
        raise SettingsFetchError(f"Discord API returned HTTP {response.status_code}")
    return _decode_settings(response.json())


def _decode_settings(payload: dict) -> bytes:
    encoded = payload.get("settings")
    if not isinstance(encoded, str):
        raise SettingsFetchError("Response has no 'settings' field")
    try:
        return base64.b64decode(encoded, validate=True)
    except binascii.Error as error:
        raise SettingsFetchError(f"Settings are not valid base64: {error}") from error
