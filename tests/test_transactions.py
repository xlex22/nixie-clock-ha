"""Tests for guarded BLE setting transactions and query sequencing."""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, call, patch

import pytest

from custom_components.nixie_clock.const import CHAR_UUID, QUERY_FRAME
from custom_components.nixie_clock.coordinator import NixieCoordinator


def make_frame(frame_type: int, footer: int) -> bytearray:
    """Return a synthetic valid 14-byte status frame."""
    frame = bytearray(range(14))
    frame[0] = frame_type
    frame[13] = footer
    return frame


class FakeWriteClient:
    """Capture writes and disconnects without using a BLE adapter."""

    def __init__(self) -> None:
        self.writes: list[tuple[str, bytes, bool]] = []
        self.events: list[str] = []
        self.disconnect = AsyncMock(
            side_effect=lambda: self.events.append("disconnect")
        )

    async def write_gatt_char(self, characteristic, payload, response=True):
        self.events.append("write")
        self.writes.append((characteristic, bytes(payload), response))


class FakeQueryClient:
    """Deliver chosen notifications when the query frame is written."""

    def __init__(self, frames: list[bytearray]) -> None:
        self.frames = frames
        self.callback = None
        self.events: list[str] = []

    async def start_notify(self, _characteristic, callback) -> None:
        self.events.append("start_notify")
        self.callback = callback

    async def write_gatt_char(self, characteristic, payload, response=True):
        assert characteristic == CHAR_UUID
        assert payload == QUERY_FRAME
        self.events.append("query")
        for frame in self.frames:
            await asyncio.sleep(0)
            self.callback(None, frame)
            self.events.append(f"frame_{frame[0]:02X}")

    async def stop_notify(self, _characteristic) -> None:
        self.events.append("stop_notify")


@pytest.mark.parametrize(
    ("frame_type", "footer", "changes"),
    [
        (0x7F, 0x55, {9: 0}),   # shared LED brightness
        (0x16, 0xE9, {8: 1}),   # mute switch
        (0x99, 0x66, {7: 30}),  # power-off timer minute
    ],
)
async def test_setting_transaction_queries_writes_and_verifies(
    frame_type: int, footer: int, changes: dict[int, int]
) -> None:
    """Each setting transaction queries first, writes, then verifies readback."""
    client = FakeWriteClient()
    before = make_frame(frame_type, footer)
    expected = bytearray(before)
    for index, value in changes.items():
        expected[index] = value

    full_readback = {
        0x7F: bytes(make_frame(0x7F, 0x55)),
        0x16: bytes(make_frame(0x16, 0xE9)),
        0x99: bytes(make_frame(0x99, 0x66)),
    }
    full_readback[frame_type] = bytes(expected)
    query_responses = [
        {frame_type: bytes(before)},
        full_readback,
    ]

    async def query_frames(_client, required=None):
        client.events.append("query")
        if required is not None:
            assert required == {frame_type}
        else:
            assert set(query_responses[-1]) == {0x7F, 0x16, 0x99}
        return query_responses.pop(0)

    coordinator = SimpleNamespace(
        _lock=asyncio.Lock(),
        _decode=NixieCoordinator._decode,
        _async_connect=AsyncMock(return_value=client),
        _query_frames=AsyncMock(side_effect=query_frames),
        data={"handshake_complete": True, "unrelated_marker": "preserve-me"},
        last_error="previous error",
    )
    coordinator._with_pending_led_changes = lambda data: data
    coordinator.async_set_updated_data = lambda data: setattr(
        coordinator, "data", data
    )

    await NixieCoordinator.async_write_setting(coordinator, frame_type, changes)

    assert coordinator._query_frames.await_args_list == [
        call(client, {frame_type}),
        call(client),
    ]
    assert len(client.writes) == 1
    characteristic, payload, response = client.writes[0]
    assert characteristic == CHAR_UUID
    assert response is True
    assert payload[0] == frame_type
    assert payload[13] == footer
    for index, value in changes.items():
        assert payload[index] == value
    for index in range(1, 13):
        if index not in changes and not (frame_type == 0x99 and 1 <= index <= 6):
            assert payload[index] == before[index]

    assert coordinator.data["unrelated_marker"] == "preserve-me"
    assert coordinator.data["handshake_complete"] is True
    assert coordinator.last_error is None
    client.disconnect.assert_awaited_once()
    assert client.events == ["query", "write", "query", "disconnect"]


async def test_setting_transaction_does_not_write_without_initial_frame() -> None:
    """A missing current frame prevents a write and still disconnects."""
    client = FakeWriteClient()
    async def query_frames(_client, _required):
        client.events.append("query")
        return {}

    coordinator = SimpleNamespace(
        _lock=asyncio.Lock(),
        _decode=NixieCoordinator._decode,
        _async_connect=AsyncMock(return_value=client),
        _query_frames=AsyncMock(side_effect=query_frames),
        data={},
        last_error=None,
    )
    coordinator._with_pending_led_changes = lambda data: data
    updates = []
    coordinator.async_set_updated_data = updates.append

    with pytest.raises(RuntimeError, match="no setting was written"):
        await NixieCoordinator.async_write_setting(coordinator, 0x7F, {9: 0})

    assert client.writes == []
    client.disconnect.assert_awaited_once()
    assert client.events == ["query", "disconnect"]
    assert updates == []


async def test_setting_transaction_rejects_mismatched_readback() -> None:
    """A write is not reported successful if the clock does not echo the value."""
    client = FakeWriteClient()
    before = make_frame(0x16, 0xE9)
    query_responses = [{0x16: bytes(before)}, {0x16: bytes(before)}]

    async def query_frames(_client, _required=None):
        client.events.append("query")
        return query_responses.pop(0)

    coordinator = SimpleNamespace(
        _lock=asyncio.Lock(),
        _decode=NixieCoordinator._decode,
        _async_connect=AsyncMock(return_value=client),
        _query_frames=AsyncMock(side_effect=query_frames),
        data={},
        last_error=None,
    )
    coordinator._with_pending_led_changes = lambda data: data
    updates = []
    coordinator.async_set_updated_data = updates.append

    with pytest.raises(RuntimeError, match="did not report"):
        await NixieCoordinator.async_write_setting(coordinator, 0x16, {8: 1})

    assert len(client.writes) == 1
    client.disconnect.assert_awaited_once()
    assert client.events == ["query", "write", "query", "disconnect"]
    assert updates == []


async def test_query_subscribes_before_sending_query_and_stops_notifications() -> None:
    """A frame-specific query listens only for the requested response frame."""
    led = make_frame(0x7F, 0x55)
    client = FakeQueryClient([led])
    coordinator = SimpleNamespace(frames={}, _notify_event=None)
    coordinator._notification = lambda sender, data: NixieCoordinator._notification(
        coordinator, sender, data
    )

    result = await NixieCoordinator._query_frames(coordinator, client, {0x7F})

    assert result == {0x7F: bytes(led)}
    assert client.events == ["start_notify", "query", "frame_7F", "stop_notify"]


async def test_full_query_waits_for_all_three_frames_before_stopping_notifications() -> None:
    """A full refresh keeps notifications active until LED, switch and timer frames arrive."""
    led = make_frame(0x7F, 0x55)
    switches = make_frame(0x16, 0xE9)
    timers = make_frame(0x99, 0x66)
    client = FakeQueryClient([led, switches, timers])
    coordinator = SimpleNamespace(frames={}, _notify_event=None)
    coordinator._notification = lambda sender, data: NixieCoordinator._notification(
        coordinator, sender, data
    )

    result = await NixieCoordinator._query_frames(coordinator, client)

    assert result == {
        0x7F: bytes(led),
        0x16: bytes(switches),
        0x99: bytes(timers),
    }
    assert client.events == [
        "start_notify",
        "query",
        "frame_7F",
        "frame_16",
        "frame_99",
        "stop_notify",
    ]



async def test_sync_time_preserves_timers_and_refreshes_three_frames_on_same_connection() -> None:
    """Time sync preserves all timer bytes and performs the full read on its write connection."""
    client = FakeWriteClient()
    before = make_frame(0x99, 0x66)
    before[7:13] = bytes((10, 11, 12, 13, 14, 15))

    led = make_frame(0x7F, 0x55)
    led[1:11] = bytes((1, 2, 3, 4, 5, 6, 7, 8, 128, 3))
    switches = make_frame(0x16, 0xE9)
    switches[1:9] = bytes((1, 1, 0, 0, 1, 1, 0, 1))
    after_time = make_frame(0x99, 0x66)
    after_time[7:13] = before[7:13]

    full_status = {
        0x7F: bytes(led),
        0x16: bytes(switches),
        0x99: bytes(after_time),
    }

    async def query_frames(_client, required=None):
        client.events.append("query")
        if required is not None:
            assert required == {0x99}
            return {0x99: bytes(before)}
        assert set(full_status) == {0x7F, 0x16, 0x99}
        return full_status

    coordinator = SimpleNamespace(
        _lock=asyncio.Lock(),
        _async_connect=AsyncMock(return_value=client),
        _query_frames=AsyncMock(side_effect=query_frames),
        _decode=NixieCoordinator._decode,
        _with_pending_led_changes=lambda data: data,
        data={"previous": "keep"},
        last_sync=None,
        last_refresh=None,
        async_request_refresh=AsyncMock(),
    )
    coordinator.async_set_updated_data = lambda data: setattr(coordinator, "data", data)

    fixed_now = datetime(2027, 1, 1, 12, 34, 56, tzinfo=timezone.utc)
    with patch(
        "custom_components.nixie_clock.coordinator.dt_util.now",
        return_value=fixed_now,
    ):
        result = await NixieCoordinator.async_sync_time(coordinator)

    expected_frame = bytes(
        [0x99, 56, 34, 12, 1, 1, 27, *before[7:13], 0x66]
    )
    assert client.writes == [(CHAR_UUID, expected_frame, True)]
    assert coordinator._query_frames.await_args_list == [
        call(client, {0x99}),
        call(client),
    ]
    assert client.events == ["query", "write", "query", "disconnect"]
    assert client.disconnect.await_count == 1
    coordinator.async_request_refresh.assert_not_awaited()
    assert coordinator.last_sync == fixed_now.isoformat()
    assert coordinator.last_refresh is not None
    assert coordinator.data["previous"] == "keep"
    assert coordinator.data["handshake_complete"] is True
    assert coordinator.data["brightness"] == 128
    assert result == expected_frame.hex(" ").upper()


async def test_sync_time_does_not_write_without_initial_time_frame() -> None:
    """A missing timer/time frame prevents the clock's time from being overwritten."""
    client = FakeWriteClient()
    coordinator = SimpleNamespace(
        _lock=asyncio.Lock(),
        _async_connect=AsyncMock(return_value=client),
        _query_frames=AsyncMock(return_value={}),
    )

    with pytest.raises(RuntimeError, match="no time was written"):
        await NixieCoordinator.async_sync_time(coordinator)

    assert client.writes == []
    client.disconnect.assert_awaited_once()
