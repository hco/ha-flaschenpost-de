"""Sensor platform for flaschenpost_de."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.util import dt as dt_util

from .entity import FlaschenpostEntity

if TYPE_CHECKING:
    from datetime import datetime

    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.entity_platform import AddEntitiesCallback

    from .coordinator import FlaschenpostDataUpdateCoordinator
    from .data import FlaschenpostConfigEntry

ENTITY_DESCRIPTIONS = (
    SensorEntityDescription(
        key="order_status",
        name="Order Status",
        icon="mdi:package-variant",
    ),
    SensorEntityDescription(
        key="order_number",
        name="Order Number",
        icon="mdi:identifier",
    ),
    SensorEntityDescription(
        key="total_price",
        name="Total Price",
        icon="mdi:currency-eur",
        device_class=SensorDeviceClass.MONETARY,
    ),
    SensorEntityDescription(
        key="delivery_eta_from",
        name="Delivery ETA From",
        icon="mdi:clock-time-four",
        device_class=SensorDeviceClass.TIMESTAMP,
    ),
    SensorEntityDescription(
        key="delivery_eta_until",
        name="Delivery ETA Until",
        icon="mdi:clock-time-four",
        device_class=SensorDeviceClass.TIMESTAMP,
    ),
    SensorEntityDescription(
        key="current_stops_before_arrival",
        name="Current Stops Before Arrival",
        icon="mdi:map-marker-distance",
    ),
    SensorEntityDescription(
        key="current_estimated_time_of_arrival",
        name="Current Estimated Time of Arrival",
        icon="mdi:clock-time-four",
        device_class=SensorDeviceClass.TIMESTAMP,
    ),
    SensorEntityDescription(
        key="trip_stop",
        name="Trip Stop",
        icon="mdi:map-marker",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,  # noqa: ARG001 Unused function argument: `hass`
    entry: FlaschenpostConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensor platform."""
    async_add_entities(
        FlaschenpostSensor(
            coordinator=entry.runtime_data.coordinator,
            entity_description=entity_description,
        )
        for entity_description in ENTITY_DESCRIPTIONS
    )


class FlaschenpostSensor(FlaschenpostEntity, SensorEntity):
    """Flaschenpost Sensor class."""

    def __init__(
        self,
        coordinator: FlaschenpostDataUpdateCoordinator,
        entity_description: SensorEntityDescription,
    ) -> None:
        """Initialize the sensor class."""
        super().__init__(coordinator)
        self.entity_description = entity_description
        self._attr_unique_id = (
            f"{coordinator.config_entry.entry_id}_{entity_description.key}"
        )

    @property
    def native_value(self) -> str | float | datetime | None:  # noqa: C901, PLR0915, PLR0911, PLR0912
        """Return the native value of the sensor."""
        order = self.coordinator.data

        if not order or not isinstance(order, dict):
            return None

        key = self.entity_description.key

        if key == "order_status":
            custom_fields = order.get("custom", {})
            if custom_fields:
                fields = custom_fields.get("fields", {})
                return fields.get("OfficialStatusIconState", "Unknown")
            return None

        if key == "order_number":
            return order.get("orderNumber")

        if key == "total_price":
            total_price = order.get("totalPrice", {})
            if total_price:
                cent_amount = total_price.get("centAmount", 0)
                # Convert cents to euros
                return round(cent_amount / 100.0, 2)
            return None

        if key == "delivery_eta_from":
            custom_fields = order.get("custom", {})
            if custom_fields:
                fields = custom_fields.get("fields", {})
                eta_from_str = fields.get("OfficialStatusETAFrom")
                if eta_from_str:
                    try:
                        eta_from = dt_util.parse_datetime(eta_from_str)
                        if eta_from:
                            return eta_from
                    except (ValueError, TypeError):
                        pass
            return None

        if key == "delivery_eta_until":
            custom_fields = order.get("custom", {})
            if custom_fields:
                fields = custom_fields.get("fields", {})
                eta_until_str = fields.get("OfficialStatusETAUntil")
                if eta_until_str:
                    try:
                        eta_until = dt_util.parse_datetime(eta_until_str)
                        if eta_until:
                            return eta_until
                    except (ValueError, TypeError):
                        pass
            return None

        if key == "current_stops_before_arrival":
            custom_fields = order.get("custom", {})
            if custom_fields:
                fields = custom_fields.get("fields", {})
                stops = fields.get("CurrentStopsBeforeArrival")
                if stops is not None:
                    try:
                        return int(stops)
                    except (ValueError, TypeError):
                        return stops
            return None

        if key == "current_estimated_time_of_arrival":
            custom_fields = order.get("custom", {})
            if custom_fields:
                fields = custom_fields.get("fields", {})
                eta_str = fields.get("CurrentEstimatedTimeOfArrival")
                if eta_str:
                    try:
                        eta = dt_util.parse_datetime(eta_str)
                        if eta:
                            return eta
                    except (ValueError, TypeError):
                        pass
            return None

        if key == "trip_stop":
            custom_fields = order.get("custom", {})
            if custom_fields:
                fields = custom_fields.get("fields", {})
                return fields.get("TripStop")

        return None

    @property
    def extra_state_attributes(self) -> dict[str, datetime | None]:
        """Return extra state attributes."""
        key = self.entity_description.key

        # Add updated_at attribute for the new in-transit sensors
        if key in (
            "current_stops_before_arrival",
            "current_estimated_time_of_arrival",
            "trip_stop",
        ):
            return {
                "updated_at": self.coordinator.last_update_success,
            }

        return {}
