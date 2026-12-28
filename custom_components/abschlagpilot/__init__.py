"""The AbschlagPilot integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import AbschlagPilotApiClient
from .const import (
    CONF_API_KEY,
    CONF_BASE_URL,
    CONF_PROPERTY_ID,
    CONF_SCAN_INTERVAL,
    DEFAULT_BASE_URL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    PLATFORMS,
)
from .coordinator import AbschlagPilotDataUpdateCoordinator

type AbschlagPilotConfigEntry = ConfigEntry[AbschlagPilotDataUpdateCoordinator]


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
    return unload_ok
