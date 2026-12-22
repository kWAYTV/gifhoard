import base64

import httpx
import pytest
import respx

from gifhoard.favorites import InvalidTokenError, SettingsFetchError, fetch_frecency_settings
from gifhoard.favorites.settings_client import FRECENCY_SETTINGS_URL


@respx.mock
async def test_decodes_settings_blob():
    respx.get(FRECENCY_SETTINGS_URL).respond(json={"settings": base64.b64encode(b"\x01").decode()})
    async with httpx.AsyncClient() as client:
        assert await fetch_frecency_settings(client, "t") == b"\x01"


@respx.mock
@pytest.mark.parametrize(("status", "error"), [(401, InvalidTokenError), (500, SettingsFetchError)])
async def test_maps_http_errors(status, error):
    respx.get(FRECENCY_SETTINGS_URL).respond(status)
    async with httpx.AsyncClient() as client:
        with pytest.raises(error):
            await fetch_frecency_settings(client, "t")
