"""Utilities for FranklinWH integration."""

import franklinwh
import franklinwh_direct_or_cloud
import httpx2

from homeassistant.core import HomeAssistant
from homeassistant.helpers.httpx_client import (
    SSL_ALPN_HTTP11_HTTP2,
    create_async_httpx_client,
)
from homeassistant.util.hass_dict import HassKey

from .const import DOMAIN
from .data import MessageStats

_HTTPX_CLIENT: HassKey[httpx2.AsyncClient] = HassKey(f"{DOMAIN}_httpx_client")


class MessageStatsClient(franklinwh_direct_or_cloud.Client):
    """Client for fetching messages from FranklinWH."""

    async def get_message_stats(self) -> MessageStats:
        """Fetch message statistics from FranklinWH."""
        unread = await self.get_unread_message_count()
        return MessageStats(
            unread=unread,
        )


async def get_client(
    hass: HomeAssistant,
    username: str,
    password: str,
    gateway_id: str,
    *,
    direct_connect_host: str = "",
) -> tuple[franklinwh.TokenFetcher, MessageStatsClient]:
    """Create a franklinwh TokenFetcher and Client."""

    if (http_client := hass.data.get(_HTTPX_CLIENT)) is None:
        http_client = hass.data[_HTTPX_CLIENT] = create_async_httpx_client(
            hass, alpn_protocols=SSL_ALPN_HTTP11_HTTP2
        )
    # Resetting the factory discards the library's shared client, so only do it for a new hass.
    if franklinwh.HttpClientFactory.client is not http_client:
        franklinwh.HttpClientFactory.set_client_factory(lambda: http_client)
    token_fetcher = franklinwh.TokenFetcher(username, password)
    client = MessageStatsClient(token_fetcher, gateway_id, direct_connect_host=direct_connect_host)
    await client.refresh_token()
    return (token_fetcher, client)
