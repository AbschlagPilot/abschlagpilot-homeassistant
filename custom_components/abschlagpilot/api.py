"""API client for AbschlagPilot."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .const import DEFAULT_BASE_URL

REQUEST_TIMEOUT_SECONDS = 30
GET_RETRY_DELAY_SECONDS = 2


class AbschlagPilotAuthError(Exception):
    """Raised when API authentication fails (401/403)."""


class AbschlagPilotConnectionError(Exception):
    """Raised when connecting to AbschlagPilot fails."""


class AbschlagPilotApiClient:
    """Async HTTP client for AbschlagPilot Home Assistant endpoints."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
    ) -> None:
        self._session = session
        self._api_key = api_key.strip()
        self._base_url = (base_url or DEFAULT_BASE_URL).strip().rstrip("/")

    @property
    def base_url(self) -> str:
        return self._base_url

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Accept": "application/json",
        }

    async def _request_json(
        self,
        method: str,
        path: str,
        params: dict[str, str] | None = None,
        json_body: dict[str, Any] | None = None,
    ) -> Any:
        url = f"{self._base_url}{path}"
        max_attempts = 2 if method.upper() == "GET" else 1

        for attempt in range(1, max_attempts + 1):
            try:
                async with asyncio.timeout(REQUEST_TIMEOUT_SECONDS):
                    async with self._session.request(
                        method,
                        url,
                        headers=self._headers(),
                        params=params,
                        json=json_body,
                    ) as response:
                        if response.status in (401, 403):
                            raise AbschlagPilotAuthError(
                                f"Authentication failed with status {response.status}"
                            )
                        if response.status != 200:
                            text = await response.text()
                            raise AbschlagPilotConnectionError(
                                f"Unexpected HTTP {response.status}: {text[:200]}"
                            )
                        return await response.json()
            except AbschlagPilotAuthError:
                raise
            except AbschlagPilotConnectionError:
                raise
            except TimeoutError as err:
                if attempt < max_attempts:
                    await asyncio.sleep(GET_RETRY_DELAY_SECONDS)
                    continue
                raise AbschlagPilotConnectionError(
                    f"Timeout nach {REQUEST_TIMEOUT_SECONDS}s bei {method} {path}"
                ) from err
            except aiohttp.ClientError as err:
                if attempt < max_attempts:
                    await asyncio.sleep(GET_RETRY_DELAY_SECONDS)
                    continue
                detail = str(err) or type(err).__name__
                raise AbschlagPilotConnectionError(
                    f"Error communicating with AbschlagPilot ({method} {path}): {detail}"
                ) from err

    async def async_get_properties(self) -> list[dict[str, Any]]:
        """Fetch all accessible properties for the Config Flow dropdown."""
        data = await self._request_json("GET", "/api/integrations/ha/properties")
        if not isinstance(data, list):
            raise AbschlagPilotConnectionError("Invalid properties response format")
        return data

    async def async_get_sensors(
        self, property_id: str | None = None
    ) -> dict[str, Any]:
        """Fetch all sensor metrics for a property in a single poll."""
        params = {"property_id": property_id} if property_id else None
        data = await self._request_json("GET", "/api/integrations/ha/sensors", params=params)
        if not isinstance(data, dict):
            raise AbschlagPilotConnectionError("Invalid sensors response format")
        return data

    async def async_push_readings(
        self, readings: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Push meter readings from Home Assistant to AbschlagPilot."""
        data = await self._request_json(
            "POST",
            "/api/integrations/readings/push",
            json_body={"readings": readings},
        )
        if not isinstance(data, dict):
            raise AbschlagPilotConnectionError("Invalid push response format")
        return data
