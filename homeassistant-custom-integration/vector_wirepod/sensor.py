from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import DOMAIN

SCAN_INTERVAL = timedelta(seconds=30)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([VectorBatterySensor(data)])


class VectorBatterySensor(SensorEntity):
    _attr_name = "Vector Battery Voltage"
    _attr_icon = "mdi:battery"
    _attr_native_unit_of_measurement = "V"

    def __init__(self, data: dict[str, Any]) -> None:
        self._data = data
        self._attr_unique_id = f"{data['serial']}_battery"
        self._attr_available = True

    async def async_update(self) -> None:
        resp = await self._data["get_battery"]()
        if not resp:
            self._attr_available = False
            return
        self._attr_available = True
        try:
            volts = resp.get("battery_volts") or resp.get("batteryVolts")
            if isinstance(volts, (int, float)):
                self._attr_native_value = round(float(volts), 2)
        except Exception:
            self._attr_available = False

