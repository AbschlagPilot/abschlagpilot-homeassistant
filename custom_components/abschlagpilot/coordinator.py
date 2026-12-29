"""DataUpdateCoordinator for AbschlagPilot."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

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

    async def async_push_configured_readings(
        self, meter_mappings: dict[str, str]
    ) -> dict[str, Any] | None:
        """Read configured HA sensor states and push them to AbschlagPilot."""
        if not meter_mappings:
            _LOGGER.info("Keine Zähler-Zuordnungen für den Push konfiguriert.")
            return None

        today_str = dt_util.now().strftime("%Y-%m-%d")
        readings: list[dict[str, Any]] = []

        for meter_id, entity_id in meter_mappings.items():
            if not entity_id:
                continue
            state = self.hass.states.get(entity_id)
            if state is None or str(state.state).strip().lower() in (
                "unknown",
                "unavailable",
                "",
                "none",
            ):
                _LOGGER.warning(
                    "Überspringe Sensor %s (Zustand ungültig: %s)",
                    entity_id,
                    state.state if state else "None",
                )
                continue

            try:
                val = float(str(state.state).replace(",", ".").strip())
            except ValueError:
                _LOGGER.warning(
                    "Konnte Sensorwert von %s (%s) nicht als Zahl parsen.",
                    entity_id,
                    state.state,
                )
                continue

            readings.append(
                {
                    "meter_id": meter_id,
                    "value": val,
                    "date": today_str,
                    "note": "Home Assistant Auto-Sync",
                }
            )

        if not readings:
            _LOGGER.info("Keine gültigen Sensorwerte zum Senden gefunden.")
            return None

        result = await self.client.async_push_readings(readings)
        _LOGGER.info(
            "AbschlagPilot Push abgeschlossen: neu=%s, aktualisiert=%s, übersprungen=%s",
            result.get("created_count", 0),
            result.get("updated_count", 0),
            result.get("skipped_count", 0),
        )
        for item in result.get("results") or []:
            if item.get("status") in ("skipped", "error"):
                _LOGGER.warning(
                    "AbschlagPilot Push übersprungen/abgelehnt für %s (%s): %s",
                    item.get("meter_name") or item.get("meter_id"),
                    item.get("action"),
                    item.get("message"),
                )
        await self.async_request_refresh()
        return result
