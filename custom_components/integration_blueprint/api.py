"""Flaschenpost API Client."""

from __future__ import annotations

import socket
from typing import Any

import aiohttp
import async_timeout

from .const import API_URL


class FlaschenpostApiClientError(Exception):
    """Exception to indicate a general API error."""


class FlaschenpostApiClientCommunicationError(
    FlaschenpostApiClientError,
):
    """Exception to indicate a communication error."""


class FlaschenpostApiClientAuthenticationError(
    FlaschenpostApiClientError,
):
    """Exception to indicate an authentication error."""


def _verify_response_or_raise(response: aiohttp.ClientResponse) -> None:
    """Verify that the response is valid."""
    if response.status in (401, 403):
        msg = "Invalid cookie - authentication failed"
        raise FlaschenpostApiClientAuthenticationError(
            msg,
        )
    response.raise_for_status()


class FlaschenpostApiClient:
    """Flaschenpost API Client."""

    def __init__(
        self,
        cookie: str,
        session: aiohttp.ClientSession,
    ) -> None:
        """Initialize Flaschenpost API Client."""
        self._cookie = cookie
        self._session = session

    async def async_get_active_order(self) -> dict[str, Any] | None:
        """Get active order from the API."""
        response_data = await self._api_wrapper(
            method="get",
            url=API_URL,
            headers={"Cookie": self._cookie},
        )

        # Check if there are any results
        if not response_data or not response_data.get("results"):
            return None

        # Return the first order if available
        results = response_data.get("results", [])
        if results and len(results) > 0:
            return results[0]

        return None

    async def _api_wrapper(
        self,
        method: str,
        url: str,
        data: dict | None = None,
        headers: dict | None = None,
    ) -> Any:
        """Get information from the API."""
        try:
            async with async_timeout.timeout(10):
                response = await self._session.request(
                    method=method,
                    url=url,
                    headers=headers,
                    json=data,
                )
                _verify_response_or_raise(response)
                return await response.json()

        except TimeoutError as exception:
            msg = f"Timeout error fetching information - {exception}"
            raise FlaschenpostApiClientCommunicationError(
                msg,
            ) from exception
        except (aiohttp.ClientError, socket.gaierror) as exception:
            msg = f"Error fetching information - {exception}"
            raise FlaschenpostApiClientCommunicationError(
                msg,
            ) from exception
        except Exception as exception:  # pylint: disable=broad-except
            msg = f"Something really wrong happened! - {exception}"
            raise FlaschenpostApiClientError(
                msg,
            ) from exception
