"""Time synchronization button."""
from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up the time sync button."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([NixieSyncButton(coordinator, entry)])


class NixieSyncButton(CoordinatorEntity, ButtonEntity):
    """Button that synchronizes the clock time."""

    _attr_name = "Sync time"
    _attr_icon = "mdi:clock-check"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, entry):
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_sync_time"
        self._attr_device_info = coordinator.device_info

    async def async_press(self):
        """Query state, preserve timers, and send current local time."""
        await self.coordinator.async_sync_time()
