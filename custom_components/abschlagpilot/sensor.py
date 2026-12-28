"""Sensor platform for AbschlagPilot."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfEnergy, UnitOfVolume
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_BASE_URL, CONF_PROPERTY_ID, CONF_PROPERTY_NAME, DEFAULT_BASE_URL, DOMAIN
from .coordinator import AbschlagPilotDataUpdateCoordinator


@dataclass(frozen=True, kw_only=True)
class AbschlagPilotSensorEntityDescription(SensorEntityDescription):
    """Describes an AbschlagPilot sensor entity."""

    value_fn: Callable[[dict[str, Any]], Any]
    exists_fn: Callable[[dict[str, Any]], bool] = lambda data: True
    attrs_fn: Callable[[dict[str, Any]], dict[str, Any] | None] | None = None


def _utility(data: dict[str, Any], key: str) -> dict[str, Any] | None:
    return (data.get("utilities") or {}).get(key)


SENSOR_DESCRIPTIONS: tuple[AbschlagPilotSensorEntityDescription, ...] = (
    AbschlagPilotSensorEntityDescription(
        key="total_balance",
        translation_key="total_balance",
        native_unit_of_measurement="EUR",
        device_class=SensorDeviceClass.MONETARY,
        icon="mdi:scale-balance",
        value_fn=lambda d: (d.get("summary") or {}).get("total_balance"),
        attrs_fn=lambda d: d.get("summary"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="total_recommended_installment",
        translation_key="total_recommended_installment",
        native_unit_of_measurement="EUR",
        device_class=SensorDeviceClass.MONETARY,
        icon="mdi:cash-check",
        value_fn=lambda d: (d.get("summary") or {}).get("total_recommended_installment"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="total_monthly_installment",
        translation_key="total_monthly_installment",
        native_unit_of_measurement="EUR",
        device_class=SensorDeviceClass.MONETARY,
        icon="mdi:cash",
        value_fn=lambda d: (d.get("summary") or {}).get("total_monthly_installment"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="total_installment_diff",
        translation_key="total_installment_diff",
        native_unit_of_measurement="EUR",
        device_class=SensorDeviceClass.MONETARY,
        icon="mdi:cash-plus",
        value_fn=lambda d: (d.get("summary") or {}).get("total_installment_diff"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="recommendation_status",
        translation_key="recommendation_status",
        icon="mdi:lightbulb-on-outline",
        value_fn=lambda d: (d.get("summary") or {}).get("recommendation_status"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="electricity_balance",
        translation_key="electricity_balance",
        native_unit_of_measurement="EUR",
        device_class=SensorDeviceClass.MONETARY,
        icon="mdi:flash",
        exists_fn=lambda d: _utility(d, "electricity") is not None,
        value_fn=lambda d: (_utility(d, "electricity") or {}).get("balance"),
        attrs_fn=lambda d: _utility(d, "electricity"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="electricity_annual_consumption",
        translation_key="electricity_annual_consumption",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:lightning-bolt",
        exists_fn=lambda d: _utility(d, "electricity") is not None,
        value_fn=lambda d: (_utility(d, "electricity") or {}).get("actual_annual_consumption"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="gas_balance",
        translation_key="gas_balance",
        native_unit_of_measurement="EUR",
        device_class=SensorDeviceClass.MONETARY,
        icon="mdi:fire",
        exists_fn=lambda d: _utility(d, "gas") is not None,
        value_fn=lambda d: (_utility(d, "gas") or {}).get("balance"),
        attrs_fn=lambda d: _utility(d, "gas"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="gas_annual_consumption_kwh",
        translation_key="gas_annual_consumption_kwh",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:fire-circle",
        exists_fn=lambda d: _utility(d, "gas") is not None
        and (_utility(d, "gas") or {}).get("actual_annual_consumption_kwh") is not None,
        value_fn=lambda d: (_utility(d, "gas") or {}).get("actual_annual_consumption_kwh"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="gas_annual_consumption_m3",
        translation_key="gas_annual_consumption_m3",
        native_unit_of_measurement=UnitOfVolume.CUBIC_METERS,
        device_class=SensorDeviceClass.GAS,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:meter-gas",
        exists_fn=lambda d: _utility(d, "gas") is not None
        and (_utility(d, "gas") or {}).get("unit") == "m³",
        value_fn=lambda d: (_utility(d, "gas") or {}).get("actual_annual_consumption"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="water_balance",
        translation_key="water_balance",
        native_unit_of_measurement="EUR",
        device_class=SensorDeviceClass.MONETARY,
        icon="mdi:water",
        exists_fn=lambda d: _utility(d, "water") is not None,
        value_fn=lambda d: (_utility(d, "water") or {}).get("balance"),
        attrs_fn=lambda d: _utility(d, "water"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="water_annual_consumption",
        translation_key="water_annual_consumption",
        native_unit_of_measurement=UnitOfVolume.CUBIC_METERS,
        device_class=SensorDeviceClass.WATER,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:water-pump",
        exists_fn=lambda d: _utility(d, "water") is not None,
        value_fn=lambda d: (_utility(d, "water") or {}).get("actual_annual_consumption"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="solar_savings",
        translation_key="solar_savings",
        native_unit_of_measurement="EUR",
        device_class=SensorDeviceClass.MONETARY,
        icon="mdi:solar-power",
        exists_fn=lambda d: _utility(d, "solar") is not None,
        value_fn=lambda d: (_utility(d, "solar") or {}).get("total_solar_savings_eur"),
        attrs_fn=lambda d: _utility(d, "solar"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="solar_total_kwh",
        translation_key="solar_total_kwh",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:solar-panel",
        exists_fn=lambda d: _utility(d, "solar") is not None,
        value_fn=lambda d: (_utility(d, "solar") or {}).get("total_solar_kwh"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="solar_coverage_percent",
        translation_key="solar_coverage_percent",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:solar-panel-large",
        exists_fn=lambda d: _utility(d, "solar") is not None,
        value_fn=lambda d: (_utility(d, "solar") or {}).get("solar_coverage_percent"),
    ),
    AbschlagPilotSensorEntityDescription(
        key="latest_month_total_cost",
        translation_key="latest_month_total_cost",
        native_unit_of_measurement="EUR",
        device_class=SensorDeviceClass.MONETARY,
        icon="mdi:calendar-month",
        exists_fn=lambda d: d.get("latest_month") is not None,
        value_fn=lambda d: (d.get("latest_month") or {}).get("total_cost"),
        attrs_fn=lambda d: d.get("latest_month"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up AbschlagPilot sensors from a config entry."""
    coordinator: AbschlagPilotDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    data = coordinator.data or {}

    entities = [
        AbschlagPilotSensorEntity(coordinator, entry, description)
        for description in SENSOR_DESCRIPTIONS
        if description.exists_fn(data)
    ]
    async_add_entities(entities)


class AbschlagPilotSensorEntity(
    CoordinatorEntity[AbschlagPilotDataUpdateCoordinator], SensorEntity
):
    """Representation of an AbschlagPilot sensor."""

    entity_description: AbschlagPilotSensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: AbschlagPilotDataUpdateCoordinator,
        entry: ConfigEntry,
        description: AbschlagPilotSensorEntityDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        meta = (coordinator.data or {}).get("meta") or {}
        property_id = meta.get("property_id") or entry.data.get(CONF_PROPERTY_ID) or entry.entry_id
        property_name = meta.get("property_name") or entry.data.get(CONF_PROPERTY_NAME) or "Haushalt"
        base_url = entry.data.get(CONF_BASE_URL, DEFAULT_BASE_URL)

        self._attr_unique_id = f"{property_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, property_id)},
            name=f"AbschlagPilot – {property_name}",
            manufacturer="AbschlagPilot",
            model="Energie-Cockpit",
            sw_version=meta.get("app_version"),
            configuration_url=base_url,
        )

    @property
    def native_value(self) -> Any:
        """Return the state of the sensor."""
        return self.entity_description.value_fn(self.coordinator.data or {})

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return optional extra state attributes."""
        if self.entity_description.attrs_fn is None:
            return None
        return self.entity_description.attrs_fn(self.coordinator.data or {})
