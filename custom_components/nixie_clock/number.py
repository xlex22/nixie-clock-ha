"""Editable LED numeric settings."""
from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


NUMBER_FIELDS = {
    "brightness": ("Brightness", 9),
    "hue_1": ("Group 1 hue", 1),
    "saturation_1": ("Group 1 saturation", 2),
    "hue_2": ("Group 2 hue", 3),
    "saturation_2": ("Group 2 saturation", 4),
    "hue_3": ("Group 3 hue", 5),
    "saturation_3": ("Group 3 saturation", 6),
    "hue_4": ("Group 4 hue", 7),
    "saturation_4": ("Group 4 saturation", 8),
}


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up editable LED number entities."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        NixieNumber(coordinator, entry, key, name, index)
        for key, (name, index) in NUMBER_FIELDS.items()
    )


class NixieNumber(CoordinatorEntity, NumberEntity):
    """Write one byte in the LED settings frame."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_min_value = 0
    _attr_native_max_value = 255
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator, entry, key, name, index):
        super().__init__(coordinator)
        self.key = key
        self.index = index
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{key}_control"
        self._attr_device_info = coordinator.device_info
        self._attr_icon = "mdi:brightness-6" if key == "brightness" else "mdi:palette"

    @property
    def native_value(self):
        """Return the latest reported or queued slider value."""
        return self.coordinator.data.get(self.key) if self.coordinator.data else None

    async def async_set_native_value(self, value: float) -> None:
        """Queue this change for a debounced, combined LED-frame write."""
        await self.coordinator.async_queue_led_change(self.index, int(value))
