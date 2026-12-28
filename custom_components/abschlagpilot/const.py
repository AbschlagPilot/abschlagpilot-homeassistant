"""Constants for the AbschlagPilot integration."""

from homeassistant.const import Platform

DOMAIN = "abschlagpilot"
DEFAULT_BASE_URL = "https://abschlagpilot.de"

CONF_BASE_URL = "base_url"
CONF_API_KEY = "api_key"
CONF_PROPERTY_ID = "property_id"
CONF_PROPERTY_NAME = "property_name"
CONF_SCAN_INTERVAL = "scan_interval"

CONF_PUSH_ENABLED = "push_enabled"
CONF_PUSH_TIME = "push_time"
CONF_METER_MAPPINGS = "meter_mappings"

DEFAULT_SCAN_INTERVAL = 3600
MIN_SCAN_INTERVAL = 300
MAX_SCAN_INTERVAL = 86400
DEFAULT_PUSH_TIME = "23:55:00"

SERVICE_PUSH_READINGS = "push_readings"

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.BUTTON]
