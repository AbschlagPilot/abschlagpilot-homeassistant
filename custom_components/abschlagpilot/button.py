"""Button platform for AbschlagPilot."""

from __future__ import annotations

import logging

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_BASE_URL,
    CONF_METER_MAPPINGS,
    CONF_PROPERTY_ID,
    CONF_PROPERTY_NAME,
    DEFAULT_BASE_URL,
    DOMAIN,
)
from .coordinator import AbschlagPilotDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up AbschlagPilot button entities from a config entry."""
    coordinator: AbschlagPilotDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([AbschlagPilotPushNowButton(coordinator, entry)])


class AbschlagPilotPushNowButton(
    CoordinatorEntity[AbschlagPilotDataUpdateCoordinator], ButtonEntity
):
    """Button to immediately push configured HA meter sensors to AbschlagPilot."""

    _attr_has_entity_name = True
    _attr_translation_key = "push_now"
    _attr_icon = "mdi:cloud-upload-outline"

    def __init__(
        self,
        coordinator: AbschlagPilotDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(coordinator)
        self._entry = entry
        meta = (coordinator.data or {}).get("meta") or {}
        property_id = (
            meta.get("property_id")
            or entry.data.get(CONF_PROPERTY_ID)
            or entry.entry_id
        )
        property_name = (
            meta.get("property_name")
            or entry.data.get(CONF_PROPERTY_NAME)
            or "Haushalt"
        )
        base_url = entry.data.get(CONF_BASE_URL, DEFAULT_BASE_URL)

        self._attr_unique_id = f"{property_id}_push_now"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, property_id)},
            name=f"AbschlagPilot – {property_name}",
            manufacturer="AbschlagPilot",
            model="Energie-Cockpit",
            sw_version=meta.get("app_version"),
            configuration_url=base_url,
        )

    @property
    def available(self) -> bool:
        """Keep push button usable even if the last scheduled poll failed."""
        return True

    async def async_press(self) -> None:
        """Handle button press."""
        meter_mappings = dict(self._entry.options.get(CONF_METER_MAPPINGS) or {})
        if not meter_mappings:
            _LOGGER.warning(
                "Zählerstände konnten nicht gesendet werden: Bitte zuerst unter Integration -> Konfigurieren mindestens einen Zähler-Sensor zuordnen."
            )
            return
        await self.coordinator.async_push_configured_readings(meter_mappings)
