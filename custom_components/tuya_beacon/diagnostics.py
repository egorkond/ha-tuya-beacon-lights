"""Diagnostics for Tuya Beacon."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from . import TuyaBeaconConfigEntry


async def async_get_config_entry_diagnostics(
    _hass: HomeAssistant, entry: TuyaBeaconConfigEntry
) -> dict[str, Any]:
    status = entry.runtime_data.coordinator.data
    return {
        "power_only": bool(entry.data.get("power_only", False)),
        "ready": bool(status.get("ready")),
        "protocol_confirmed": bool(status.get("protocol_confirmed")),
    }
