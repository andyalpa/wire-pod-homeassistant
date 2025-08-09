from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import async_timeout
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

DOMAIN = "vector_wirepod"


@dataclass
class VectorConfig:
    host: str
    serial: str


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})

    session = async_get_clientsession(hass)
    base = entry.data["host"].rstrip("/")
    serial = entry.data["serial"]

    async def async_get_battery() -> dict[str, Any] | None:
        url = f"{base}/api-sdk/get_battery?serial={serial}"
        try:
            async with async_timeout.timeout(10):
                async with session.get(url) as resp:
                    if resp.status != 200:
                        return None
                    return await resp.json(content_type=None)
        except Exception:
            return None

    async def async_call(path: str) -> bool:
        url = f"{base}{path}"
        try:
            async with async_timeout.timeout(10):
                async with session.get(url) as resp:
                    return resp.status == 200
        except Exception:
            return False

    hass.data[DOMAIN][entry.entry_id] = {
        "session": session,
        "host": base,
        "serial": serial,
        "get_battery": async_get_battery,
        "call": async_call,
    }

    await hass.config_entries.async_forward_entry_setups(entry, ["sensor"])

    async def async_handle_say_text(call):
        text = call.data.get("text", "")
        eid = call.data.get("entry_id", entry.entry_id)
        data = hass.data[DOMAIN].get(eid)
        if not data:
            return
        path = f"/api-sdk/say_text?serial={data['serial']}&text={text}"
        await data["call"](path)

    async def async_handle_move_wheels(call):
        left = call.data.get("left")
        right = call.data.get("right")
        eid = call.data.get("entry_id", entry.entry_id)
        data = hass.data[DOMAIN].get(eid)
        if not data:
            return
        path = f"/api-sdk/move_wheels?serial={data['serial']}&lw={left}&rw={right}"
        await data["call"](path)

    async def async_handle_move_head(call):
        speed = call.data.get("speed")
        eid = call.data.get("entry_id", entry.entry_id)
        data = hass.data[DOMAIN].get(eid)
        if not data:
            return
        path = f"/api-sdk/move_head?serial={data['serial']}&speed={speed}"
        await data["call"](path)

    async def async_handle_move_lift(call):
        speed = call.data.get("speed")
        eid = call.data.get("entry_id", entry.entry_id)
        data = hass.data[DOMAIN].get(eid)
        if not data:
            return
        path = f"/api-sdk/move_lift?serial={data['serial']}&speed={speed}"
        await data["call"](path)

    hass.services.async_register(DOMAIN, "say_text", async_handle_say_text)
    hass.services.async_register(DOMAIN, "move_wheels", async_handle_move_wheels)
    hass.services.async_register(DOMAIN, "move_head", async_handle_move_head)
    hass.services.async_register(DOMAIN, "move_lift", async_handle_move_lift)
    
    async def async_handle_assume_control(call):
        eid = call.data.get("entry_id", entry.entry_id)
        data = hass.data[DOMAIN].get(eid)
        if not data:
            return
        path = f"/api-sdk/assume_behavior_control?serial={data['serial']}&priority=high"
        await data["call"](path)

    async def async_handle_release_control(call):
        eid = call.data.get("entry_id", entry.entry_id)
        data = hass.data[DOMAIN].get(eid)
        if not data:
            return
        path = f"/api-sdk/release_behavior_control?serial={data['serial']}"
        await data["call"](path)

    hass.services.async_register(DOMAIN, "assume_control", async_handle_assume_control)
    hass.services.async_register(DOMAIN, "release_control", async_handle_release_control)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, ["sensor"])
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok

