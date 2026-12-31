"""Native Home Assistant lights for the four clock digits."""
from __future__ import annotations

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_HS_COLOR,
    ColorMode,
    LightEntity,
)
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


DIGIT_NAMES = {
    1: "Hour first digit",
    2: "Hour second digit",
    3: "Minute first digit",
    4: "Minute second digit",
}


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up the four individually addressable clock digits as lights."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        NixieColourGroupLight(coordinator, entry, group)
        for group in range(1, 5)
    )


class NixieColourGroupLight(CoordinatorEntity, LightEntity):
    """Represent one clock digit as a native HS light."""

    _attr_supported_color_modes = {ColorMode.HS}
    _attr_icon = "mdi:led-strip-variant"

    def __init__(self, coordinator, entry, group: int):
        super().__init__(coordinator)
        self.group = group
        self.hue_index = 1 + (group - 1) * 2
        self.saturation_index = self.hue_index + 1
        self.hue_key = f"hue_{group}"
        self.saturation_key = f"saturation_{group}"
        self._attr_name = DIGIT_NAMES[group]
        self._attr_unique_id = f"{entry.entry_id}_colour_group_{group}"
        self._attr_device_info = coordinator.device_info

    @property
    def is_on(self) -> bool | None:
        """All four groups share the clock's single global brightness byte."""
        if not self.coordinator.data or self.coordinator.data.get("brightness") is None:
            return None
        return self.coordinator.data["brightness"] > 0

    @property
    def color_mode(self):
        """Return HS mode while the shared backlight is on."""
        return ColorMode.HS if self.is_on else None

    @property
    def brightness(self) -> int | None:
        """Return the clock's shared brightness level (1–255)."""
        if not self.coordinator.data:
            return None
        value = self.coordinator.data.get("brightness")
        return value if value and value > 0 else None

    @property
    def hs_color(self) -> tuple[float, float] | None:
        """Convert the group's raw 0–255 hue/saturation bytes to HS."""
        if not self.coordinator.data:
            return None
        hue = self.coordinator.data.get(self.hue_key)
        saturation = self.coordinator.data.get(self.saturation_key)
        if hue is None or saturation is None:
            return None
        return (round(hue * 360.0 / 255.0, 2), round(saturation * 100.0 / 255.0, 2))

    async def async_turn_on(self, **kwargs):
        """Queue colour and shared brightness updates as one LED-frame write."""
        changes = {}

        hs_color = kwargs.get(ATTR_HS_COLOR)
        if hs_color is not None:
            hue, saturation = hs_color
            changes[self.hue_index] = round((float(hue) % 360.0) * 255.0 / 360.0)
            changes[self.saturation_index] = round(
                max(0.0, min(100.0, float(saturation))) * 255.0 / 100.0
            )

        brightness = kwargs.get(ATTR_BRIGHTNESS)
        if brightness is not None:
            changes[9] = max(1, min(255, int(brightness)))
        elif not self.is_on:
            # A plain turn_on from the off state should restore a visible level.
            changes[9] = 255

        if changes:
            await self.coordinator.async_queue_led_changes(changes)

    async def async_turn_off(self, **kwargs):
        """Turn off the shared backlight; this affects all four colour groups."""
        await self.coordinator.async_queue_led_change(9, 0)
