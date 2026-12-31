"""Diagnostic sensors for the NIXIE clock."""
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


SENSORS = {
    "brightness": ("Brightness reported", None, None),
    "backlight_mode": ("Backlight mode reported", None, "mdi:lightbulb"),
    "mute": ("Mute reported", None, "mdi:volume-off"),
    "colon_blink": ("Colon blink reported", None, "mdi:clock-digital"),
    "remote_lock": ("Remote lock reported", None, "mdi:lock"),
    "power_off_timer_enabled": ("Power-off timer reported", None, "mdi:timer"),
    "power_on_timer_enabled": ("Power-on timer reported", None, "mdi:timer"),
    "alarm_enabled": ("Alarm enabled reported", None, "mdi:alarm"),
    "handshake_complete": ("Protocol handshake", None, "mdi:bluetooth-connect"),
    "last_refresh": ("Last successful refresh", None, "mdi:clock-check-outline"),
}


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up diagnostic sensors."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        NixieSensor(coordinator, entry, key, *metadata)
        for key, metadata in SENSORS.items()
    )


class NixieSensor(CoordinatorEntity, SensorEntity):
    """Represent a value reported by the clock."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, entry, key, name, unit, icon):
        super().__init__(coordinator)
        self.key = key
        self._attr_name = f"Nixie {name}"
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_native_unit_of_measurement = unit
        if key == "last_refresh":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
        self._attr_device_info = coordinator.device_info
        if icon:
            self._attr_icon = icon

    @property
    def native_value(self):
        """Return the latest value."""
        return self.coordinator.data.get(self.key) if self.coordinator.data else None
