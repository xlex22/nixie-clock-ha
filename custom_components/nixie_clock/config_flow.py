"""Config flow for the NIXIE clock."""
from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.components import bluetooth
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult

from .const import CONF_ADDRESS, DOMAIN


class NixieConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for NIXIE clock."""

    VERSION = 1

    async def async_step_bluetooth(self, discovery_info) -> FlowResult:
        """Handle Bluetooth discovery."""
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()
        self.context["title_placeholders"] = {"name": discovery_info.name or "NIXIE"}
        self._discovered_address = discovery_info.address
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input=None) -> FlowResult:
        """Confirm a discovered clock."""
        if user_input is not None:
            return self.async_create_entry(
                title="Nixie Clock",
                data={CONF_ADDRESS: self._discovered_address},
            )
        return self.async_show_form(
            step_id="confirm",
            description_placeholders={"address": self._discovered_address},
        )

    async def async_step_user(self, user_input=None) -> FlowResult:
        """Manually configure a clock by Bluetooth address."""
        errors = {}
        if user_input is not None:
            address = user_input[CONF_ADDRESS].strip().upper()
            await self.async_set_unique_id(address)
            self._abort_if_unique_id_configured()
            device = bluetooth.async_ble_device_from_address(
                self.hass, address, connectable=True
            )
            if device is None:
                errors["base"] = "device_not_found"
            else:
                return self.async_create_entry(
                    title="Nixie Clock",
                    data={CONF_ADDRESS: address},
                )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_ADDRESS): str}),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Get the options flow."""
        return NixieOptionsFlow(config_entry)


class NixieOptionsFlow(config_entries.OptionsFlow):
    """Handle integration options."""

    def __init__(self, config_entry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        """Manage options (none currently exposed)."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(step_id="init", data_schema=vol.Schema({}))
