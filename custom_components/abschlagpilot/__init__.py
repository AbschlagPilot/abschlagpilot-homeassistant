"""The AbschlagPilot integration."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_time_change

from .api import AbschlagPilotApiClient
from .const import (
    CONF_API_KEY,
    CONF_BASE_URL,
    CONF_METER_MAPPINGS,
    CONF_PROPERTY_ID,
    CONF_PUSH_ENABLED,
    CONF_PUSH_TIME,
    CONF_SCAN_INTERVAL,
    DEFAULT_BASE_URL,
    DEFAULT_PUSH_TIME,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    PLATFORMS,
    SERVICE_PUSH_READINGS,
)
from .coordinator import AbschlagPilotDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

type AbschlagPilotConfigEntry = ConfigEntry[AbschlagPilotDataUpdateCoordinator]


def _parse_push_time(raw_time: str) -> tuple[int, int]:
    """Parse HH:MM or HH:MM:SS into (hour, minute)."""
    try:
        parts = str(raw_time or DEFAULT_PUSH_TIME).strip().split(":")
        hour = min(max(int(parts[0]), 0), 23)
        minute = min(max(int(parts[1]), 0), 59) if len(parts) > 1 else 0
        return hour, minute
    except (ValueError, IndexError):
        return 23, 55


async def async_setup_entry(
    hass: HomeAssistant, entry: AbschlagPilotConfigEntry
) -> bool:
    """Set up AbschlagPilot from a config entry."""
    session = async_get_clientsession(hass)
    client = AbschlagPilotApiClient(
        session=session,
        api_key=entry.data[CONF_API_KEY],
        base_url=entry.data.get(CONF_BASE_URL, DEFAULT_BASE_URL),
    )
    scan_interval = int(
        entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    )
    coordinator = AbschlagPilotDataUpdateCoordinator(
        hass=hass,
        client=client,
        property_id=entry.data.get(CONF_PROPERTY_ID),
        scan_interval=scan_interval,
    )

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    # Optional scheduled daily push (HA -> AbschlagPilot)
    push_enabled = bool(entry.options.get(CONF_PUSH_ENABLED, False))
    meter_mappings = dict(entry.options.get(CONF_METER_MAPPINGS) or {})
    if push_enabled and meter_mappings:
        hour, minute = _parse_push_time(
            str(entry.options.get(CONF_PUSH_TIME, DEFAULT_PUSH_TIME))
        )

        async def _scheduled_push(_now: Any) -> None:
            await coordinator.async_push_configured_readings(meter_mappings)

        entry.async_on_unload(
            async_track_time_change(
                hass, _scheduled_push, hour=hour, minute=minute, second=0
            )
        )

    # Register global push service once
    if not hass.services.has_service(DOMAIN, SERVICE_PUSH_READINGS):

        async def _handle_push_service(call: ServiceCall) -> None:
            target_entry_id = call.data.get("entry_id")
            entries = hass.config_entries.async_entries(DOMAIN)
            for cfg_entry in entries:
                if target_entry_id and cfg_entry.entry_id != target_entry_id:
                    continue
                mappings = dict(cfg_entry.options.get(CONF_METER_MAPPINGS) or {})
                coord = hass.data.get(DOMAIN, {}).get(cfg_entry.entry_id)
                if coord and mappings:
                    await coord.async_push_configured_readings(mappings)
                elif coord:
                    _LOGGER.info(
                        "Überspringe %s beim Push-Service: keine Zähler-Zuordnungen hinterlegt.",
                        cfg_entry.title,
                    )

        hass.services.async_register(
            DOMAIN,
            SERVICE_PUSH_READINGS,
            _handle_push_service,
            schema=vol.Schema({vol.Optional("entry_id"): str}),
        )

    return True


async def _async_update_listener(
    hass: HomeAssistant, entry: AbschlagPilotConfigEntry
) -> None:
    """Handle options update."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(
    hass: HomeAssistant, entry: AbschlagPilotConfigEntry
) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
        if not hass.data.get(DOMAIN):
            hass.services.async_remove(DOMAIN, SERVICE_PUSH_READINGS)
    return unload_ok
