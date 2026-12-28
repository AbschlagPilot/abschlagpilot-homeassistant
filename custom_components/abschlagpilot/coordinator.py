"""DataUpdateCoordinator for AbschlagPilot."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    AbschlagPilotApiClient,
    AbschlagPilotAuthError,
    AbschlagPilotConnectionError,
)
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class AbschlagPilotDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator to fetch AbschlagPilot sensor data on a schedule."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: AbschlagPilotApiClient,
        property_id: str | None,
        scan_interval: int = DEFAULT_SCAN_INTERVAL,
    ) -> None:
        self.client = client
        self.property_id = property_id
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch latest sensor payload from AbschlagPilot."""
        try:
            return await self.client.async_get_sensors(self.property_id)
        except AbschlagPilotAuthError as err:
            raise ConfigEntryAuthFailed(
                "API-Schlüssel ungültig oder widerrufen. Bitte neu authentifizieren."
            ) from err
        except AbschlagPilotConnectionError as err:
            raise UpdateFailed(f"Fehler beim Abrufen der AbschlagPilot-Daten: {err}") from err
