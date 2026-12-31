"""BLE protocol and coordinator."""
from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

from bleak import BleakClient
from bleak_retry_connector import BleakClientWithServiceCache, establish_connection
from homeassistant.components import bluetooth
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import CHAR_UUID, CONF_ADDRESS, DOMAIN, QUERY_FRAME

_LOGGER = logging.getLogger(__name__)


class NixieCoordinator(DataUpdateCoordinator):
    """Manage BLE communication with a NIXIE clock."""

    def __init__(self, hass, entry):
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(minutes=5),
        )
        self.entry = entry
        self.address = entry.data[CONF_ADDRESS]
        self.frames: dict[int, bytes] = {}
        self.last_error = None
        self.last_sync = None
        self._lock = asyncio.Lock()
        self._notify_event: asyncio.Event | None = None

    async def async_setup(self):
        """Perform the first status refresh."""
        await self.async_config_entry_first_refresh()

    async def async_shutdown(self):
        """No persistent BLE connection is held between operations."""

    def _notification(self, _sender, data: bytearray):
        """Collect protocol notifications."""
        raw = bytes(data)
        if len(raw) != 14:
            return

        expected_footers = {0x7F: 0x55, 0x16: 0xE9, 0x99: 0x66}
        if raw[0] not in expected_footers or raw[13] != expected_footers[raw[0]]:
            return

        self.frames[raw[0]] = raw
        if self._notify_event:
            self._notify_event.set()

    async def _query_frames(self, client: BleakClient) -> dict[int, bytes]:
        """Subscribe, request status, and collect the three known responses."""
        self.frames = {}
        self._notify_event = asyncio.Event()
        await client.start_notify(CHAR_UUID, self._notification)
        try:
            await client.write_gatt_char(CHAR_UUID, QUERY_FRAME, response=True)
            deadline = asyncio.get_running_loop().time() + 5

            while len(self.frames) < 3:
                # Clear first, then re-check the frames to avoid losing a
                # notification that arrives between the condition and wait.
                self._notify_event.clear()
                if len(self.frames) >= 3:
                    break

                remaining = deadline - asyncio.get_running_loop().time()
                if remaining <= 0:
                    break
                try:
                    await asyncio.wait_for(self._notify_event.wait(), timeout=remaining)
                except asyncio.TimeoutError:
                    break

            return dict(self.frames)
        finally:
            await client.stop_notify(CHAR_UUID)

    async def _async_connect(self):
        """Connect using Home Assistant's BLE device and retry connector."""
        device = bluetooth.async_ble_device_from_address(
            self.hass, self.address, connectable=True
        )
        if device is None:
            raise RuntimeError(
                "Clock not found by Home Assistant Bluetooth. "
                "Check that it is powered on and in range."
            )

        return await establish_connection(
            BleakClientWithServiceCache,
            device,
            name=self.entry.title or f"Nixie Clock ({self.address})",
            max_attempts=4,
            timeout=15,
        )

    async def _connect_and_query(self):
        """Connect, query status, and always disconnect."""
        client = await self._async_connect()
        try:
            return await self._query_frames(client)
        finally:
            await client.disconnect()

    async def _async_update_data(self):
        """Poll the clock for its current reported settings."""
        async with self._lock:
            try:
                frames = await self._connect_and_query()
            except Exception as err:
                self.last_error = str(err)
                raise UpdateFailed(f"BLE communication failed: {err}") from err

            self.last_error = None
            return self._decode(frames)

    @staticmethod
    def _decode(frames):
        """Decode observed frame types into diagnostic values."""
        led = frames.get(0x7F)
        switches = frames.get(0x16)
        time_frame = frames.get(0x99)

        result = {
            "led_frame": led.hex(" ").upper() if led else None,
            "switch_frame": switches.hex(" ").upper() if switches else None,
            "time_frame": time_frame.hex(" ").upper() if time_frame else None,
            "handshake_complete": all(
                frame is not None for frame in (led, switches, time_frame)
            ),
        }

        if led:
            result.update(
                {
                    "brightness": led[9],
                    "backlight_mode": led[10],
                    "hue_1": led[1],
                    "saturation_1": led[2],
                }
            )

        if switches:
            result.update(
                {
                    "power_off_timer_enabled": bool(switches[1]),
                    "power_on_timer_enabled": bool(switches[2]),
                    "alarm_enabled": bool(switches[3]),
                    "hour_12": bool(switches[5]),
                    "colon_blink": bool(switches[6]),
                    "remote_lock": bool(switches[7]),
                    "mute": bool(switches[8]),
                }
            )

        if time_frame:
            result.update(
                {
                    "timer_off_minute": time_frame[7],
                    "timer_off_hour": time_frame[8],
                    "timer_on_minute": time_frame[9],
                    "timer_on_hour": time_frame[10],
                    "alarm_minute": time_frame[11],
                    "alarm_hour": time_frame[12],
                }
            )

        return result

    async def async_sync_time(self):
        """Query first, preserve timer bytes, then write local wall-clock time."""
        async with self._lock:
            client = await self._async_connect()
            try:
                frames = await self._query_frames(client)

                old_time = frames.get(0x99)
                if old_time is None or any(
                    frame_type not in frames for frame_type in (0x16, 0x7F)
                ):
                    raise RuntimeError(
                        "Clock did not return all three status frames; no time was written"
                    )

                now = dt_util.now()
                # Preserve all six timer bytes received from the clock.
                frame = bytes(
                    [
                        0x99,
                        now.second,
                        now.minute,
                        now.hour,
                        now.day,
                        now.month,
                        now.year % 100,
                        *old_time[7:13],
                        0x66,
                    ]
                )
                await client.write_gatt_char(CHAR_UUID, frame, response=True)
                self.last_sync = now.isoformat()
            finally:
                await client.disconnect()

        await self.async_request_refresh()
        return frame.hex(" ").upper()
