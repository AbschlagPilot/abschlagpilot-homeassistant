"""Binary sensor platform for AbschlagPilot."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_BASE_URL, CONF_PROPERTY_ID, CONF_PROPERTY_NAME, DEFAULT_BASE_URL, DOMAIN
from .coordinator import AbschlagPilotDataUpdateCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up AbschlagPilot binary sensors from a config entry."""
    coordinator: AbschlagPilotDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([AbschlagPilotAlertsBinarySensor(coordinator, entry)])


class AbschlagPilotAlertsBinarySensor(
    CoordinatorEntity[AbschlagPilotDataUpdateCoordinator], BinarySensorEntity
):
    """Binary sensor indicating active contract or overdue meter reading alerts."""

    _attr_has_entity_name = True
    _attr_translation_key = "alerts"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(
        self,
        coordinator: AbschlagPilotDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(coordinator)
        meta = (coordinator.data or {}).get("meta") or {}
        property_id = meta.get("property_id") or entry.data.get(CONF_PROPERTY_ID) or entry.entry_id
        property_name = meta.get("property_name") or entry.data.get(CONF_PROPERTY_NAME) or "Haushalt"
        base_url = entry.data.get(CONF_BASE_URL, DEFAULT_BASE_URL)

        self._attr_unique_id = f"{property_id}_alerts"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, property_id)},
            name=f"AbschlagPilot – {property_name}",
            manufacturer="AbschlagPilot",
            model="Energie-Cockpit",
            sw_version=meta.get("app_version"),
            configuration_url=base_url,
        )

    @property
    def is_on(self) -> bool:
        """Return true if any contract or reading alert is active."""
        alerts = (self.coordinator.data or {}).get("alerts") or {}
        return bool(alerts.get("has_active_alerts"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return detailed alert metadata."""
        alerts = (self.coordinator.data or {}).get("alerts") or {}
        return {
            "count": alerts.get("count", 0),
            "highest_severity": alerts.get("highest_severity"),
            "next_deadline_days": alerts.get("next_deadline_days"),
            "overdue_readings_count": alerts.get("overdue_readings_count", 0),
            "overdue_threshold_days": alerts.get("overdue_threshold_days", 28),
            "items": alerts.get("items", []),
        }
