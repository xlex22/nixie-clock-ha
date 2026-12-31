"""Editable on/off settings."""
from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


SWITCH_FIELDS = {
    "power_off_timer_enabled": ("Timed power-off", 1, "mdi:timer-off"),
    "power_on_timer_enabled": ("Timed power-on", 2, "mdi:timer"),
    "alarm_enabled": ("Alarm", 3, "mdi:alarm"),
    "colon_blink": ("Blinking colon", 6, "mdi:clock-digital"),
    "remote_lock": ("Remote control lock", 7, "mdi:lock"),
    "mute": ("Mute", 8, "mdi:volume-off"),
}


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up editable switch entities."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        NixieSettingSwitch(coordinator, entry, key, name, index, icon)
        for key, (name, index, icon) in SWITCH_FIELDS.items()
    )


class NixieSettingSwitch(CoordinatorEntity, SwitchEntity):
    """Write one boolean setting in the switch frame."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, entry, key, name, index, icon):
        super().__init__(coordinator)
        self.key = key
        self.index = index
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{key}_control"
        self._attr_device_info = coordinator.device_info
        self._attr_icon = icon

    @property
    def is_on(self):
        """Return the state reported by the clock."""
        return bool(self.coordinator.data.get(self.key)) if self.coordinator.data else None

    async def async_turn_on(self, **kwargs):
        """Enable the function and verify the reported state."""
        await self.coordinator.async_set_switch_byte(self.index, 1)

    async def async_turn_off(self, **kwargs):
        """Disable the function and verify the reported state."""
        await self.coordinator.async_set_switch_byte(self.index, 0)
