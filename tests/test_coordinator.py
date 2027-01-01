"""Tests for the Nixie BLE frame decoder and validation."""
from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

from custom_components.nixie_clock.coordinator import NixieCoordinator


def make_frame(frame_type: int, footer: int) -> bytearray:
    """Return a correctly sized synthetic response frame."""
    frame = bytearray(14)
    frame[0] = frame_type
    frame[13] = footer
    return frame


def test_decode_complete_three_frame_handshake() -> None:
    """Decode all known frame types and expose all decoded fields."""
    led = make_frame(0x7F, 0x55)
    led[1:11] = bytes((10, 20, 30, 40, 50, 60, 70, 80, 128, 3))

    switches = make_frame(0x16, 0xE9)
    switches[1:9] = bytes((1, 1, 0, 0, 1, 1, 0, 1))

    timers = make_frame(0x99, 0x66)
    timers[7:13] = bytes((15, 23, 30, 7, 45, 6))

    data = NixieCoordinator._decode(
        {0x7F: bytes(led), 0x16: bytes(switches), 0x99: bytes(timers)}
    )

    assert data["handshake_complete"] is True
    assert data["brightness"] == 128
    assert data["backlight_mode"] == 3
    assert [data[f"hue_{group}"] for group in range(1, 5)] == [10, 30, 50, 70]
    assert [data[f"saturation_{group}"] for group in range(1, 5)] == [20, 40, 60, 80]
    assert data["power_off_timer_enabled"] is True
    assert data["power_on_timer_enabled"] is True
    assert data["alarm_enabled"] is False
    assert data["hour_12"] is True
    assert data["colon_blink"] is True
    assert data["remote_lock"] is False
    assert data["mute"] is True
    assert data["timer_off_minute"] == 15
    assert data["timer_off_hour"] == 23
    assert data["timer_on_minute"] == 30
    assert data["timer_on_hour"] == 7
    assert data["alarm_minute"] == 45
    assert data["alarm_hour"] == 6


def test_decode_partial_response_does_not_claim_handshake() -> None:
    """A partial response only populates fields from frames actually received."""
    led = make_frame(0x7F, 0x55)
    led[9] = 0

    data = NixieCoordinator._decode({0x7F: bytes(led)})

    assert data["handshake_complete"] is False
    assert data["brightness"] == 0
    assert "mute" not in data
    assert "alarm_hour" not in data


def test_notification_accepts_known_frame_with_valid_footer() -> None:
    """Valid frame notifications are retained and wake the waiter."""
    frame = make_frame(0x7F, 0x55)
    waiter = asyncio.Event()
    fake_coordinator = SimpleNamespace(frames={}, _notify_event=waiter)

    NixieCoordinator._notification(fake_coordinator, None, frame)

    assert fake_coordinator.frames == {0x7F: bytes(frame)}
    assert waiter.is_set()


@pytest.mark.parametrize(
    "frame",
    [
        bytearray(13),
        bytearray([0x00] + [0] * 12 + [0x00]),
        bytearray([0x7F] + [0] * 12 + [0x00]),
    ],
)
def test_notification_ignores_malformed_or_unknown_frames(frame: bytearray) -> None:
    """Unknown types, incorrect lengths and bad footers are ignored."""
    waiter = asyncio.Event()
    fake_coordinator = SimpleNamespace(frames={}, _notify_event=waiter)

    NixieCoordinator._notification(fake_coordinator, None, frame)

    assert fake_coordinator.frames == {}
    assert not waiter.is_set()


@pytest.mark.parametrize("changes", [{}, {0: 1}, {9: -1}, {9: 256}, {9: 1.5}])
async def test_led_queue_rejects_invalid_changes(changes: dict) -> None:
    """Invalid byte indexes, values and empty batches fail before scheduling work."""
    with pytest.raises(ValueError, match="Invalid LED setting byte or value"):
        await NixieCoordinator.async_queue_led_changes(SimpleNamespace(), changes)
