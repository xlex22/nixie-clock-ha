"""Tests for the Nixie BLE frame decoder and validation."""
from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest
from unittest.mock import AsyncMock

from homeassistant.helpers.update_coordinator import UpdateFailed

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



async def test_connect_and_query_disconnects_after_query_failure() -> None:
    """A failed status query must still close its BLE connection."""
    client = SimpleNamespace(disconnect=AsyncMock())
    coordinator = SimpleNamespace(
        _async_connect=AsyncMock(return_value=client),
        _query_frames=AsyncMock(side_effect=OSError("notification failed")),
    )

    with pytest.raises(OSError, match="notification failed"):
        await NixieCoordinator._connect_and_query(coordinator)

    client.disconnect.assert_awaited_once()


async def test_query_stops_notifications_when_query_write_fails() -> None:
    """A failed query write still stops the notification subscription."""
    class FailingQueryClient:
        def __init__(self) -> None:
            self.events = []

        async def start_notify(self, _characteristic, _callback) -> None:
            self.events.append("start_notify")

        async def write_gatt_char(self, _characteristic, _payload, response=True):
            self.events.append("query")
            raise OSError("GATT query write failed")

        async def stop_notify(self, _characteristic) -> None:
            self.events.append("stop_notify")

    client = FailingQueryClient()
    coordinator = SimpleNamespace(frames={}, _notify_event=None)
    coordinator._notification = lambda sender, data: NixieCoordinator._notification(
        coordinator, sender, data
    )

    with pytest.raises(OSError, match="GATT query write failed"):
        await NixieCoordinator._query_frames(coordinator, client, {0x7F})

    assert client.events == ["start_notify", "query", "stop_notify"]


async def test_update_data_wraps_ble_error_and_records_last_error() -> None:
    """A failed poll becomes UpdateFailed and is available for diagnostics."""
    coordinator = SimpleNamespace(
        _lock=asyncio.Lock(),
        _connect_and_query=AsyncMock(side_effect=OSError("adapter unavailable")),
        last_error=None,
    )

    with pytest.raises(UpdateFailed, match="BLE communication failed"):
        await NixieCoordinator._async_update_data(coordinator)

    assert coordinator.last_error == "adapter unavailable"


async def test_update_data_clears_error_after_successful_handshake() -> None:
    """A later complete poll clears the previous BLE error and updates refresh time."""
    led = make_frame(0x7F, 0x55)
    led[9] = 128
    switches = make_frame(0x16, 0xE9)
    timers = make_frame(0x99, 0x66)
    coordinator = SimpleNamespace(
        _lock=asyncio.Lock(),
        _connect_and_query=AsyncMock(
            return_value={
                0x7F: bytes(led),
                0x16: bytes(switches),
                0x99: bytes(timers),
            }
        ),
        last_error="previous BLE failure",
        last_refresh=None,
        _decode=NixieCoordinator._decode,
        _with_pending_led_changes=lambda data: data,
    )

    result = await NixieCoordinator._async_update_data(coordinator)

    assert coordinator.last_error is None
    assert coordinator.last_refresh is not None
    assert result["handshake_complete"] is True
    assert result["brightness"] == 128
    assert result["last_refresh"] == coordinator.last_refresh
