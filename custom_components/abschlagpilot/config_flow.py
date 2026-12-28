"""Config flow for AbschlagPilot integration."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
    TimeSelector,
)

from .api import (
    AbschlagPilotApiClient,
    AbschlagPilotAuthError,
    AbschlagPilotConnectionError,
)
from .const import (
    CONF_API_KEY,
    CONF_BASE_URL,
    CONF_METER_MAPPINGS,
    CONF_PROPERTY_ID,
    CONF_PROPERTY_NAME,
    CONF_PUSH_ENABLED,
    CONF_PUSH_TIME,
    CONF_SCAN_INTERVAL,
    DEFAULT_BASE_URL,
    DEFAULT_PUSH_TIME,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)


class AbschlagPilotConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for AbschlagPilot."""

    VERSION = 1

    def __init__(self) -> None:
        self._api_key: str = ""
        self._base_url: str = DEFAULT_BASE_URL
        self._properties: list[dict[str, Any]] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step (API key & base URL)."""
        errors: dict[str, str] = {}

        if user_input is not None:
            api_key = str(user_input[CONF_API_KEY]).strip()
            base_url = str(user_input.get(CONF_BASE_URL) or DEFAULT_BASE_URL).strip().rstrip("/")
            session = async_get_clientsession(self.hass)
            client = AbschlagPilotApiClient(session, api_key=api_key, base_url=base_url)

            try:
                properties = await client.async_get_properties()
            except AbschlagPilotAuthError:
                errors["base"] = "invalid_auth"
            except AbschlagPilotConnectionError:
                errors["base"] = "cannot_connect"
            else:
                if not properties:
                    errors["base"] = "no_properties"
                elif len(properties) == 1:
                    prop = properties[0]
                    await self.async_set_unique_id(prop["id"])
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=f"AbschlagPilot – {prop['name']}",
                        data={
                            CONF_API_KEY: api_key,
                            CONF_BASE_URL: base_url,
                            CONF_PROPERTY_ID: prop["id"],
                            CONF_PROPERTY_NAME: prop["name"],
                        },
                    )
                else:
                    self._api_key = api_key
                    self._base_url = base_url
                    self._properties = properties
                    return await self.async_step_select_property()

        schema = vol.Schema(
            {
                vol.Required(CONF_API_KEY): TextSelector(
                    TextSelectorConfig(type=TextSelectorType.PASSWORD)
                ),
                vol.Optional(CONF_BASE_URL, default=DEFAULT_BASE_URL): TextSelector(
                    TextSelectorConfig(type=TextSelectorType.URL)
                ),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_select_property(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Select a household when the user has access to multiple properties."""
        if user_input is not None:
            selected_id = user_input[CONF_PROPERTY_ID]
            prop = next(
                (p for p in self._properties if p["id"] == selected_id),
                self._properties[0],
            )
            await self.async_set_unique_id(prop["id"])
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=f"AbschlagPilot – {prop['name']}",
                data={
                    CONF_API_KEY: self._api_key,
                    CONF_BASE_URL: self._base_url,
                    CONF_PROPERTY_ID: prop["id"],
                    CONF_PROPERTY_NAME: prop["name"],
                },
            )

        options = [
            SelectOptionDict(
                value=p["id"],
                label=f"{p['name']} ({p.get('active_meters_count', 0)} Zähler)",
            )
            for p in self._properties
        ]
        schema = vol.Schema(
            {
                vol.Required(CONF_PROPERTY_ID, default=self._properties[0]["id"]): SelectSelector(
                    SelectSelectorConfig(options=options, mode=SelectSelectorMode.DROPDOWN)
                )
            }
        )
        return self.async_show_form(step_id="select_property", data_schema=schema)

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Handle reauthentication when the API key is invalid or revoked."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm new API key during reauthentication."""
        errors: dict[str, str] = {}
        reauth_entry = self._get_reauth_entry()

        if user_input is not None:
            new_key = str(user_input[CONF_API_KEY]).strip()
            base_url = str(reauth_entry.data.get(CONF_BASE_URL, DEFAULT_BASE_URL))
            session = async_get_clientsession(self.hass)
            client = AbschlagPilotApiClient(session, api_key=new_key, base_url=base_url)

            try:
                await client.async_get_properties()
            except AbschlagPilotAuthError:
                errors["base"] = "invalid_auth"
            except AbschlagPilotConnectionError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_update_reload_and_abort(
                    reauth_entry,
                    data_updates={CONF_API_KEY: new_key},
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_API_KEY): TextSelector(
                    TextSelectorConfig(type=TextSelectorType.PASSWORD)
                )
            }
        )
        return self.async_show_form(
            step_id="reauth_confirm", data_schema=schema, errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow."""
        return AbschlagPilotOptionsFlowHandler(config_entry)


class AbschlagPilotOptionsFlowHandler(OptionsFlow):
    """Handle options flow for AbschlagPilot."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        self._config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage integration options (polling interval & optional sensor push)."""
        coordinator = self.hass.data.get(DOMAIN, {}).get(self._config_entry.entry_id)
        meters: list[dict[str, Any]] = []
        if coordinator and coordinator.data:
            meters = coordinator.data.get("meters") or []

        # Build unique display labels per active AbschlagPilot meter
        label_to_meter_id: dict[str, str] = {}
        used_labels: set[str] = set()
        for m in meters:
            m_id = str(m.get("meter_id") or "")
            if not m_id:
                continue
            base_label = f"{m.get('name', 'Zähler')} ({m.get('unit', 'kWh')})"
            label = base_label if base_label not in used_labels else f"{base_label} [{m_id[:6]}]"
            used_labels.add(label)
            label_to_meter_id[label] = m_id

        if user_input is not None:
            new_mappings: dict[str, str] = {}
            for label, m_id in label_to_meter_id.items():
                ent_id = user_input.get(label)
                if ent_id:
                    new_mappings[m_id] = str(ent_id)

            return self.async_create_entry(
                title="",
                data={
                    CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]),
                    CONF_PUSH_ENABLED: bool(user_input.get(CONF_PUSH_ENABLED, False)),
                    CONF_PUSH_TIME: str(user_input.get(CONF_PUSH_TIME, DEFAULT_PUSH_TIME)),
                    CONF_METER_MAPPINGS: new_mappings,
                },
            )

        current_interval = self._config_entry.options.get(
            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
        )
        current_push_enabled = bool(
            self._config_entry.options.get(CONF_PUSH_ENABLED, False)
        )
        current_push_time = str(
            self._config_entry.options.get(CONF_PUSH_TIME, DEFAULT_PUSH_TIME)
        )
        existing_mappings: dict[str, str] = dict(
            self._config_entry.options.get(CONF_METER_MAPPINGS) or {}
        )

        schema_dict: dict[Any, Any] = {
            vol.Required(CONF_SCAN_INTERVAL, default=current_interval): NumberSelector(
                NumberSelectorConfig(
                    min=MIN_SCAN_INTERVAL,
                    max=MAX_SCAN_INTERVAL,
                    step=60,
                    unit_of_measurement="s",
                    mode=NumberSelectorMode.BOX,
                )
            ),
            vol.Required(CONF_PUSH_ENABLED, default=current_push_enabled): BooleanSelector(),
            vol.Required(CONF_PUSH_TIME, default=current_push_time): TimeSelector(),
        }

        for label, m_id in label_to_meter_id.items():
            existing_entity = existing_mappings.get(m_id)
            opt_key = (
                vol.Optional(label, description={"suggested_value": existing_entity})
                if existing_entity
                else vol.Optional(label)
            )
            schema_dict[opt_key] = EntitySelector(
                EntitySelectorConfig(domain="sensor")
            )

        return self.async_show_form(step_id="init", data_schema=vol.Schema(schema_dict))
