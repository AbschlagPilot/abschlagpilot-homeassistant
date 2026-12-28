"""Constants for the AbschlagPilot integration."""

from homeassistant.const import Platform

DOMAIN = "abschlagpilot"
DEFAULT_BASE_URL = "https://abschlagpilot.de"

CONF_BASE_URL = "base_url"
CONF_API_KEY = "api_key"
CONF_PROPERTY_ID = "property_id"
CONF_PROPERTY_NAME = "property_name"
CONF_SCAN_INTERVAL = "scan_interval"

DEFAULT_SCAN_INTERVAL = 3600
MIN_SCAN_INTERVAL = 300
MAX_SCAN_INTERVAL = 86400

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR]
