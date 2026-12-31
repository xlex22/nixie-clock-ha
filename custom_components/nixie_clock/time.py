"""Editable timer time entities."""
from datetime import time as dt_time

from homeassistant.components.time import TimeEntity
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


TIME_FIELDS = {
    "power_off": ("Power-off time", 7, "timer_off_hour", "timer_off_minute"),
    "power_on": ("Power-on time", 9, "timer_on_hour", "timer_on_minute"),
    "alarm": ("Alarm time", 11, "alarm_hour", "alarm_minute"),
}


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up timer time entities."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        NixieTimerTime(coordinator, entry, key, name, frame_index, hour_key, minute_key)
        for key, (name, frame_index, hour_key, minute_key) in TIME_FIELDS.items()
    )


class NixieTimerTime(CoordinatorEntity, TimeEntity):
    """Edit a clock timer without overwriting the other timer values."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, entry, key, name, frame_index, hour_key, minute_key):
        super().__init__(coordinator)
        self.key = key
        self.frame_index = frame_index
        self.hour_key = hour_key
        self.minute_key = minute_key
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{key}_time"
        self._attr_device_info = coordinator.device_info
        self._attr_icon = "mdi:clock-outline"

    @property
    def native_value(self):
        """Return the time reported by the clock."""
        if not self.coordinator.data:
            return None
        hour = self.coordinator.data.get(self.hour_key)
        minute = self.coordinator.data.get(self.minute_key)
        if hour is None or minute is None:
            return None
        return dt_time(hour=hour, minute=minute)

    async def async_set_value(self, value: dt_time):
        """Write the timer and preserve the other timer bytes."""
        await self.coordinator.async_set_timer(
            self.frame_index, value.hour, value.minute
        )
