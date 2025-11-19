"""Binary sensor platform for flaschenpost_de."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.binary_sensor import (
    BinarySensorEntity,
    BinarySensorEntityDescription,
)

from .entity import FlaschenpostEntity

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .coordinator import FlaschenpostDataUpdateCoordinator
    from .data import FlaschenpostConfigEntry

ENTITY_DESCRIPTIONS = (
    BinarySensorEntityDescription(
        key="has_active_order",
        name="Has Active Order",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001 Unused function argument: `hass`
    entry: FlaschenpostConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the binary_sensor platform."""
    async_add_entities(
        FlaschenpostBinarySensor(
            coordinator=entry.runtime_data.coordinator,
            entity_description=entity_description,
        )
        for entity_description in ENTITY_DESCRIPTIONS
    )


class FlaschenpostBinarySensor(FlaschenpostEntity, BinarySensorEntity):
    """Flaschenpost binary_sensor class."""

    def __init__(
        self,
        coordinator: FlaschenpostDataUpdateCoordinator,
        entity_description: BinarySensorEntityDescription,
    ) -> None:
        """Initialize the binary_sensor class."""
        super().__init__(coordinator)
        self.entity_description = entity_description
        self._attr_unique_id = (
            f"{coordinator.config_entry.entry_id}_{entity_description.key}"
        )

    @property
    def is_on(self) -> bool:
        """Return true if there is an active order."""
        order = self.coordinator.data
        # Check if we have a valid order (non-empty dict)
        return bool(order and isinstance(order, dict) and order.get("id"))
