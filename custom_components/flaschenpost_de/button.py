"""Button platform for flaschenpost_de."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.button import ButtonEntity

from .entity import FlaschenpostEntity

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .coordinator import FlaschenpostDataUpdateCoordinator
    from .data import FlaschenpostConfigEntry


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001 Unused function argument: `hass`
    entry: FlaschenpostConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the button platform."""
    async_add_entities(
        [
            FlaschenpostButton(
                coordinator=entry.runtime_data.coordinator,
            ),
        ],
    )


class FlaschenpostButton(FlaschenpostEntity, ButtonEntity):
    """Flaschenpost Button class."""

    _attr_name = "Refresh Data"
    _attr_icon = "mdi:refresh"

    def __init__(
        self,
        coordinator: FlaschenpostDataUpdateCoordinator,
    ) -> None:
        """Initialize the button class."""
        super().__init__(coordinator)
        self._attr_unique_id = (
            f"{coordinator.config_entry.entry_id}_refresh_data"
        )

    async def async_press(self) -> None:
        """Handle the button press."""
        await self.coordinator.async_request_refresh()

