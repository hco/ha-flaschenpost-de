"""Calendar platform for flaschenpost_de."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.util import dt as dt_util

from .entity import FlaschenpostEntity

if TYPE_CHECKING:
    from datetime import datetime

    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .coordinator import FlaschenpostDataUpdateCoordinator
    from .data import FlaschenpostConfigEntry


async def async_setup_entry(
    _hass: HomeAssistant,
    entry: FlaschenpostConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the calendar platform."""
    async_add_entities(
        [FlaschenpostCalendar(coordinator=entry.runtime_data.coordinator)]
    )


class FlaschenpostCalendar(FlaschenpostEntity, CalendarEntity):
    """Flaschenpost calendar entity for delivery windows."""

    _attr_name = "Delivery Window"

    def __init__(self, coordinator: FlaschenpostDataUpdateCoordinator) -> None:
        """Initialize calendar entity."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_delivery_window"

    @property
    def event(self) -> CalendarEvent | None:  # noqa: PLR0911
        """Return the next upcoming event."""
        order = self.coordinator.data

        if not order or not isinstance(order, dict):
            return None

        # Extract delivery window from shippingCustomFields
        shipping_custom_fields = order.get("shippingCustomFields", {})
        if not shipping_custom_fields:
            return None

        fields = shipping_custom_fields.get("fields", {})
        if not fields:
            return None

        delivery_from_str = fields.get("SelectedDeliveryFrom")
        delivery_until_str = fields.get("SelectedDeliveryUntil")

        if not delivery_from_str or not delivery_until_str:
            return None

        try:
            # Parse ISO format timestamps
            delivery_from = dt_util.parse_datetime(delivery_from_str)
            delivery_until = dt_util.parse_datetime(delivery_until_str)

            if not delivery_from or not delivery_until:
                return None

            # Get order number for description
            order_number = order.get("orderNumber", "Unknown")

            return CalendarEvent(
                summary="Flaschenpost Delivery",
                start=delivery_from,
                end=delivery_until,
                description=f"Order #{order_number}",
            )
        except (ValueError, TypeError):
            return None

    async def async_get_events(
        self,
        _hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        """Return calendar events within a datetime range."""
        event = self.event
        if event is None:
            return []

        # Check if event falls within the requested range
        if (
            event.start
            and event.end
            and event.start <= end_date
            and event.end >= start_date
        ):
            return [event]

        return []
