from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries

from . import DOMAIN


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}
        if user_input is not None:
            # minimal validation
            host: str = user_input.get("host", "").strip()
            serial: str = user_input.get("serial", "").strip()
            if host and serial:
                await self.async_set_unique_id(f"{serial}@{host}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=f"Vector {serial}", data={"host": host, "serial": serial})
            errors["base"] = "invalid_config"

        data_schema = vol.Schema({
            vol.Required("host", default="http://homeassistant.local:8080"): str,
            vol.Required("serial"): str,
        })
        return self.async_show_form(step_id="user", data_schema=data_schema, errors=errors)

