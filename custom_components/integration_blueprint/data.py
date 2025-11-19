"""Custom types for flaschenpost_de."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.loader import Integration

    from .api import FlaschenpostApiClient
    from .coordinator import FlaschenpostDataUpdateCoordinator


type FlaschenpostConfigEntry = ConfigEntry[FlaschenpostData]


@dataclass
class FlaschenpostData:
    """Data for the Flaschenpost integration."""

    client: FlaschenpostApiClient
    coordinator: FlaschenpostDataUpdateCoordinator
    integration: Integration
