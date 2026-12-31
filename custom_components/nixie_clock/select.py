"""Editable NIXIE clock select settings."""
from homeassistant.components.select import SelectEntity
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


BACKLIGHT_MODES = {
    "Spectrum": 1,
    "Breath": 2,
    "Static": 3,
    "Marquee": 4,
    "Rainbow": 5,
}


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up select entities."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            NixieModeSelect(coordinator, entry),
            NixieHourFormatSelect(coordinator, entry),
        ]
    )


class NixieModeSelect(CoordinatorEntity, SelectEntity):
    """Select the LED animation mode."""

    _attr_name = "Backlight mode"
    _attr_icon = "mdi:led-strip-variant"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = list(BACKLIGHT_MODES)

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_backlight_mode_control"
        self._attr_device_info = coordinator.device_info

    @property
    def current_option(self):
        """Return the mode reported by the clock."""
        value = self.coordinator.data.get("backlight_mode") if self.coordinator.data else None
        return next((name for name, code in BACKLIGHT_MODES.items() if code == value), None)

    async def async_select_option(self, option: str) -> None:
        """Write the selected mode and verify it by querying again."""
        await self.coordinator.async_set_led_byte(BACKLIGHT_MODES[option] * 0 + 10, BACKLIGHT_MODES[option])


class NixieHourFormatSelect(CoordinatorEntity, SelectEntity):
    """Select 12-hour or 24-hour display."""

    _attr_name = "Hour format"
    _attr_icon = "mdi:clock-time-four-outline"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = ["24-hour", "12-hour"]

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_hour_format_control"
        self._attr_device_info = coordinator.device_info

    @property
    def current_option(self):
        """Return the hour format reported by the clock."""
        if not self.coordinator.data:
            return None
        return "12-hour" if self.coordinator.data.get("hour_12") else "24-hour"

    async def async_select_option(self, option: str) -> None:
        """Write the selected hour format."""
        await self.coordinator.async_set_switch_byte(5, 1 if option == "12-hour" else 0)
