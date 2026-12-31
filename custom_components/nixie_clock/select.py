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


LIGHTING_PRESETS = {
    # Raw hue/saturation values for the four colour presets. Brightness is
    # handled separately so each preset can set the shared master level.
    "Warm white": ((22, 22, 22, 22), (32, 32, 32, 32)),
    "Amber": ((18, 18, 18, 18), (255, 255, 255, 255)),
    "Ice blue": ((150, 150, 150, 150), (220, 220, 220, 220)),
    "Ocean gradient": ((145, 160, 175, 190), (255, 255, 255, 255)),
    "Rainbow": ((0, 64, 128, 192), (255, 255, 255, 255)),
}


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up select entities."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            NixieModeSelect(coordinator, entry),
            NixieHourFormatSelect(coordinator, entry),
            NixieLightingPresetSelect(coordinator, entry),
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
        """Queue the selected mode with other pending LED-frame changes."""
        await self.coordinator.async_queue_led_change(10, BACKLIGHT_MODES[option])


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



class NixieLightingPresetSelect(CoordinatorEntity, SelectEntity):
    """Apply a named four-digit colour preset."""

    _attr_name = "Lighting preset"
    _attr_icon = "mdi:palette"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = ["Off", *LIGHTING_PRESETS]

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_lighting_preset"
        self._attr_device_info = coordinator.device_info

    @property
    def current_option(self):
        """Return a preset name only when all four digits match it exactly."""
        if not self.coordinator.data:
            return None

        # Brightness is global, so zero always reports the shared Off preset.
        if self.coordinator.data.get("brightness") == 0:
            return "Off"

        for name, (hues, saturations) in LIGHTING_PRESETS.items():
            matches = all(
                self.coordinator.data.get(f"hue_{group}") == hues[group - 1]
                and self.coordinator.data.get(f"saturation_{group}") == saturations[group - 1]
                for group in range(1, 5)
            )
            if matches:
                return name
        return None

    async def async_select_option(self, option: str) -> None:
        """Apply a lighting preset and its shared master brightness."""
        if option == "Off":
            # Keep the four stored colours intact and switch off the shared
            # master backlight for all four digits.
            changes = {9: 0}
        else:
            if option not in LIGHTING_PRESETS:
                raise ValueError(f"Unknown Nixie lighting preset: {option}")

            hues, saturations = LIGHTING_PRESETS[option]
            changes = {}
            for group in range(4):
                changes[1 + group * 2] = hues[group]
                changes[2 + group * 2] = saturations[group]

            # Restore the minimum non-zero master brightness so the selected
            # colour preset is visible. Leave the animation mode unchanged.
            changes[9] = 1

        await self.coordinator.async_queue_led_changes(changes)
