"""Tests for lighting preset selection and brightness behavior."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from custom_components.nixie_clock.select import (
    LIGHTING_PRESETS,
    NixieLightingPresetSelect,
)


class FakeCoordinator:
    """Capture queued LED writes without opening a BLE connection."""

    def __init__(self, data: dict | None = None) -> None:
        self.data = data
        self.queued_changes: list[dict[int, int]] = []

    async def async_queue_led_changes(self, changes: dict[int, int]) -> None:
        self.queued_changes.append(dict(changes))


async def apply_preset(option: str) -> FakeCoordinator:
    """Apply one preset to a small fake entity/coordinator."""
    coordinator = FakeCoordinator()
    entity = SimpleNamespace(coordinator=coordinator)
    await NixieLightingPresetSelect.async_select_option(entity, option)
    return coordinator


async def test_off_preset_only_sets_shared_brightness_to_zero() -> None:
    """Off turns off the shared backlight but keeps all stored colours untouched."""
    coordinator = await apply_preset("Off")

    assert coordinator.queued_changes == [{9: 0}]


@pytest.mark.parametrize("preset", list(LIGHTING_PRESETS))
async def test_colour_preset_sets_four_colours_and_minimum_brightness(preset: str) -> None:
    """Every colour preset updates all four digits and sets brightness to one."""
    coordinator = await apply_preset(preset)
    hues, saturations = LIGHTING_PRESETS[preset]

    expected = {9: 1}
    for group in range(4):
        expected[1 + group * 2] = hues[group]
        expected[2 + group * 2] = saturations[group]

    assert coordinator.queued_changes == [expected]
    assert 10 not in coordinator.queued_changes[0]


async def test_unknown_preset_is_rejected() -> None:
    """Unknown options must never queue a BLE update."""
    coordinator = FakeCoordinator()
    entity = SimpleNamespace(coordinator=coordinator)

    with pytest.raises(ValueError, match="Unknown Nixie lighting preset"):
        await NixieLightingPresetSelect.async_select_option(entity, "Not a preset")

    assert coordinator.queued_changes == []


@pytest.mark.parametrize("preset", list(LIGHTING_PRESETS))
def test_current_option_matches_colour_preset(preset: str) -> None:
    """The selected option reflects the current four digit colours."""
    hues, saturations = LIGHTING_PRESETS[preset]
    data = {"brightness": 1}
    for group in range(4):
        data[f"hue_{group + 1}"] = hues[group]
        data[f"saturation_{group + 1}"] = saturations[group]

    entity = SimpleNamespace(coordinator=SimpleNamespace(data=data))
    assert NixieLightingPresetSelect.current_option.fget(entity) == preset


def test_current_option_reports_off_when_shared_brightness_is_zero() -> None:
    """Zero shared brightness takes precedence over the stored colour palette."""
    entity = SimpleNamespace(
        coordinator=SimpleNamespace(data={"brightness": 0, "hue_1": 999})
    )

    assert NixieLightingPresetSelect.current_option.fget(entity) == "Off"


def test_current_option_is_none_for_custom_colour_combination() -> None:
    """A mixed/custom palette does not falsely report a built-in preset."""
    entity = SimpleNamespace(
        coordinator=SimpleNamespace(
            data={
                "brightness": 1,
                "hue_1": 1,
                "saturation_1": 1,
                "hue_2": 2,
                "saturation_2": 2,
                "hue_3": 3,
                "saturation_3": 3,
                "hue_4": 4,
                "saturation_4": 4,
            }
        )
    )

    assert NixieLightingPresetSelect.current_option.fget(entity) is None
