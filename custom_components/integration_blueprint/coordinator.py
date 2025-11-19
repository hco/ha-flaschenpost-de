"""DataUpdateCoordinator for flaschenpost_de."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    FlaschenpostApiClientAuthenticationError,
    FlaschenpostApiClientError,
)

if TYPE_CHECKING:
    from .data import FlaschenpostConfigEntry


# https://developers.home-assistant.io/docs/integration_fetching_data#coordinated-single-api-poll-for-data-for-all-entities
class FlaschenpostDataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching data from the API."""

    config_entry: FlaschenpostConfigEntry

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Initialize coordinator with default 30 minute interval."""
        super().__init__(*args, **kwargs)
        self._default_interval = timedelta(minutes=30)
        self._active_order_interval = timedelta(minutes=10)

    async def _async_update_data(self) -> Any:
        """Update data via library."""
        try:
            order_data = (
                await self.config_entry.runtime_data.client.async_get_active_order()
            )

            # Adjust update interval based on whether we have an active order
            if order_data is not None:
                # Active order found - use 10 minute interval
                if self.update_interval != self._active_order_interval:
                    self.update_interval = self._active_order_interval
            else:
                # No active order - use 30 minute interval
                if self.update_interval != self._default_interval:
                    self.update_interval = self._default_interval

            # Return order data or empty dict if no order
            return order_data if order_data is not None else {}

        except FlaschenpostApiClientAuthenticationError as exception:
            raise ConfigEntryAuthFailed(exception) from exception
        except FlaschenpostApiClientError as exception:
            raise UpdateFailed(exception) from exception
