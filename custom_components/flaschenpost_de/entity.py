"""FlaschenpostEntity class."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, DOMAIN
from .coordinator import FlaschenpostDataUpdateCoordinator


class FlaschenpostEntity(CoordinatorEntity[FlaschenpostDataUpdateCoordinator]):
    """FlaschenpostEntity class."""

    _attr_attribution = ATTRIBUTION

    def __init__(self, coordinator: FlaschenpostDataUpdateCoordinator) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_device_info = DeviceInfo(
            identifiers={
                (
                    DOMAIN,
                    coordinator.config_entry.entry_id,
                ),
            },
            name="Flaschenpost.de",
            manufacturer="Flaschenpost",
            model="Order Tracker",
        )
