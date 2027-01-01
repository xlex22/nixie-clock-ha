"""Tests for native digit-light state and byte conversion."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from custom_components.nixie_clock.light import NixieDigitLight


class FakeCoordinator:
    """Capture queued light writes without opening a BLE connection."""

    def __init__(self, data: dict | None = None) -> None:
        self.data = data
        self.queued_changes: list[dict[int, int]] = []
        self.queued_single_changes: list[tuple[int, int]] = []

    async def async_queue_led_changes(self, changes: dict[int, int]) -> None:
        self.queued_changes.append(dict(changes))

    async def async_queue_led_change(self, index: int, value: int) -> None:
        self.queued_single_changes.append((index, value))

    async def async_add_listener(self, _listener):
        """Provide the coordinator listener API used by CoordinatorEntity."""
        return lambda: None

    @property
    def device_info(self):
        return {"identifiers": {("nixie_clock", "test-clock")}}


@pytest.mark.parametrize(
    ("brightness", "expected"),
    [(0, False), (1, True), (120, True), (255, True)],
)
def test_all_digits_share_the_master_on_state(brightness: int, expected: bool) -> None:
    """Every digit reports on/off from the same master brightness byte."""
    entity = SimpleNamespace(coordinator=FakeCoordinator({"brightness": brightness}))

    assert NixieDigitLight.is_on.fget(entity) is expected
    assert NixieDigitLight.brightness.fget(entity) == (brightness or None)


def test_light_converts_raw_hs_bytes_to_home_assistant_values() -> None:
    """Raw 0-255 hue/saturation values convert to HA HS units."""
    entity = SimpleNamespace(
        coordinator=FakeCoordinator({"hue_1": 128, "saturation_1": 255}),
        hue_key="hue_1",
        saturation_key="saturation_1",
    )

    assert NixieDigitLight.hs_color.fget(entity) == (round(128 * 360.0 / 255.0, 2), 100.0)


async def test_turn_on_converts_hs_and_clamps_brightness() -> None:
    """Turn-on writes the correct colour bytes and bounded master brightness."""
    coordinator = FakeCoordinator()
    entity = SimpleNamespace(
        coordinator=coordinator,
        hue_index=1,
        saturation_index=2,
        is_on=False,
    )

    await NixieDigitLight.async_turn_on(
        entity, hs_color=(180, 50), brightness=300
    )

    assert coordinator.queued_changes == [{1: 128, 2: 128, 9: 255}]


async def test_plain_turn_on_from_off_restores_full_brightness() -> None:
    """A plain turn_on from shared-off state restores a visible level."""
    coordinator = FakeCoordinator()
    entity = SimpleNamespace(
        coordinator=coordinator,
        hue_index=1,
        saturation_index=2,
        is_on=False,
    )

    await NixieDigitLight.async_turn_on(entity)

    assert coordinator.queued_changes == [{9: 255}]


async def test_turn_off_uses_shared_brightness_byte() -> None:
    """Turning off one digit changes the shared master brightness only."""
    coordinator = FakeCoordinator()
    entity = SimpleNamespace(coordinator=coordinator)

    await NixieDigitLight.async_turn_off(entity)

    assert coordinator.queued_single_changes == [(9, 0)]



def test_light_does_not_override_home_assistant_group_property() -> None:
    """A digit light keeps HA's reserved group property unset and entity IDs stable."""
    coordinator = FakeCoordinator()
    entry = SimpleNamespace(entry_id="test_entry")

    entity = NixieDigitLight(coordinator, entry, 1)

    assert entity.group is None
    assert entity.hue_index == 1
    assert entity.saturation_index == 2
    assert entity._attr_unique_id == "test_entry_colour_group_1"
