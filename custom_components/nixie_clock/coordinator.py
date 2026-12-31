"""BLE protocol coordinator and guarded settings writes."""
from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from time import perf_counter

from bleak import BleakClient
from bleak_retry_connector import BleakClientWithServiceCache, establish_connection
from homeassistant.components import bluetooth
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import CHAR_UUID, CONF_ADDRESS, DOMAIN, QUERY_FRAME

_LOGGER = logging.getLogger(__name__)

_FRAME_FOOTERS = {0x7F: 0x55, 0x16: 0xE9, 0x99: 0x66}
_ALLOWED_WRITE_INDICES = {
    0x7F: set(range(1, 11)),
    0x16: {1, 2, 3, 5, 6, 7, 8},
    0x99: set(range(7, 13)),
}
_LED_NUMBER_KEYS = {
    1: "hue_1",
    2: "saturation_1",
    3: "hue_2",
    4: "saturation_2",
    5: "hue_3",
    6: "saturation_3",
    7: "hue_4",
    8: "saturation_4",
    9: "brightness",
}
_LED_DEBOUNCE_SECONDS = 0.65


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
        self._pending_led_changes: dict[int, int] = {}
        self._led_debounce_task: asyncio.Task | None = None
        self._last_led_change_at: float | None = None

    @property
    def device_info(self) -> DeviceInfo:
        """Return the shared device registry information."""
        return DeviceInfo(
            identifiers={(DOMAIN, self.address)},
            name="Nixie Clock",
            model="NixTime-W Wendy",
        )

    async def async_setup(self):
        """Perform the first status refresh."""
        await self.async_config_entry_first_refresh()

    async def async_shutdown(self):
        """Cancel the debounce timer and flush any queued slider changes."""
        task = self._led_debounce_task
        self._led_debounce_task = None
        if task:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        if self._pending_led_changes:
            await self._flush_led_changes()

    def _notification(self, _sender, data: bytearray):
        """Collect protocol notifications."""
        raw = bytes(data)
        if len(raw) != 14:
            return
        if raw[0] not in _FRAME_FOOTERS or raw[13] != _FRAME_FOOTERS[raw[0]]:
            return

        self.frames[raw[0]] = raw
        if self._notify_event:
            self._notify_event.set()

    async def _query_frames(self, client: BleakClient) -> dict[int, bytes]:
        """Subscribe, request status, and collect LED, switch and time reports."""
        query_started = perf_counter()
        self.frames = {}
        self._notify_event = asyncio.Event()
        await client.start_notify(CHAR_UUID, self._notification)
        try:
            await client.write_gatt_char(CHAR_UUID, QUERY_FRAME, response=True)
            deadline = asyncio.get_running_loop().time() + 5

            while len(self.frames) < 3:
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

            received = dict(self.frames)
            elapsed = perf_counter() - query_started
            missing = sorted({0x7F, 0x16, 0x99} - set(received))
            if missing:
                _LOGGER.warning(
                    "Nixie status query took %.2fs and returned %s/3 frames; "
                    "missing frame types: %s",
                    elapsed,
                    len(received),
                    ", ".join(f"0x{kind:02X}" for kind in missing),
                )
            else:
                _LOGGER.info("Nixie status query received all 3 frames in %.2fs", elapsed)
            return received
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

    def _with_pending_led_changes(self, data: dict) -> dict:
        """Overlay queued slider values so the UI stays responsive."""
        if not self._pending_led_changes:
            return data
        result = dict(data)
        for index, value in self._pending_led_changes.items():
            key = _LED_NUMBER_KEYS.get(index)
            if key:
                result[key] = value
        return result

    async def _async_update_data(self):
        """Poll the clock for its current reported settings."""
        async with self._lock:
            try:
                frames = await self._connect_and_query()
            except Exception as err:
                self.last_error = str(err)
                raise UpdateFailed(f"BLE communication failed: {err}") from err

            self.last_error = None
            return self._with_pending_led_changes(self._decode(frames))

    @staticmethod
    def _decode(frames):
        """Decode the three observed response frame types."""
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
                }
            )
            for group in range(4):
                result[f"hue_{group + 1}"] = led[1 + group * 2]
                result[f"saturation_{group + 1}"] = led[2 + group * 2]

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

    async def async_queue_led_change(self, index: int, value: int):
        """Debounce and batch brightness and colour-slider changes."""
        if (
            index not in _LED_NUMBER_KEYS
            or not isinstance(value, int)
            or not 0 <= value <= 255
        ):
            raise ValueError("Invalid LED setting byte or value")

        # Keep the latest value for each slider. Changes to different sliders
        # inside the debounce window are sent together in one LED frame.
        self._pending_led_changes[index] = value
        self._last_led_change_at = perf_counter()
        _LOGGER.debug(
            "Queued Nixie LED slider update: byte %s=%s; pending bytes: %s",
            index,
            value,
            sorted(self._pending_led_changes),
        )

        if self.data:
            self.async_set_updated_data(
                self._with_pending_led_changes(dict(self.data))
            )

        # Use a cancellable asyncio task rather than a callback timer. This
        # makes the trailing-edge debounce explicit: only the last slider
        # event in the quiet period can start the BLE transaction.
        task = self._led_debounce_task
        if task and not task.done():
            task.cancel()
        self._led_debounce_task = self.hass.async_create_task(
            self._flush_led_after_debounce()
        )

    async def _flush_led_after_debounce(self):
        """Wait for the quiet period, then flush the accumulated LED changes."""
        try:
            await asyncio.sleep(_LED_DEBOUNCE_SECONDS)
        except asyncio.CancelledError:
            return

        # Clear the timer handle before the BLE transaction. New slider
        # movements during a write can therefore schedule a separate batch
        # without cancelling the in-flight write.
        self._led_debounce_task = None
        quiet_period = (
            perf_counter() - self._last_led_change_at
            if self._last_led_change_at is not None
            else 0.0
        )
        _LOGGER.info(
            "Nixie LED debounce expired after %.3f seconds; starting batch",
            quiet_period,
        )
        self._last_led_change_at = None
        await self._flush_led_changes()

    async def _flush_led_changes(self):
        """Send all queued LED-slider changes in one verified frame."""
        if not self._pending_led_changes:
            return

        changes = dict(self._pending_led_changes)
        self._pending_led_changes.clear()

        try:
            _LOGGER.info(
                "Sending Nixie LED slider batch (%s setting(s))",
                len(changes),
            )
            await self.async_write_setting(0x7F, changes)
            _LOGGER.debug(
                "Applied batched Nixie LED settings: %s",
                ", ".join(f"byte {index}={value}" for index, value in sorted(changes.items())),
            )
        except Exception as err:
            self.last_error = str(err)
            _LOGGER.exception("Unable to apply queued Nixie LED settings: %s", err)
            # Restore the UI to the values actually reported by the clock.
            try:
                await self.async_request_refresh()
            except Exception as refresh_err:
                _LOGGER.warning("Unable to refresh Nixie settings after failed LED write: %s", refresh_err)

    async def async_write_setting(self, frame_type: int, changes: dict[int, int]):
        """Read current state, change selected bytes, write and verify by re-query."""
        if frame_type not in _ALLOWED_WRITE_INDICES:
            raise ValueError(f"Unsupported frame type: {frame_type:#04x}")
        if not changes or any(
            index not in _ALLOWED_WRITE_INDICES[frame_type]
            or not isinstance(value, int)
            or not 0 <= value <= 255
            for index, value in changes.items()
        ):
            raise ValueError("Invalid setting byte or value")

        updated_data = None
        timings = {
            "lock_wait": 0.0,
            "connect": 0.0,
            "initial_query": 0.0,
            "write": 0.0,
            "verify_query": 0.0,
            "disconnect": 0.0,
        }
        total_started = perf_counter()
        lock_started = perf_counter()

        try:
            async with self._lock:
                timings["lock_wait"] = perf_counter() - lock_started
                client = None
                try:
                    phase_started = perf_counter()
                    client = await self._async_connect()
                    timings["connect"] = perf_counter() - phase_started

                    phase_started = perf_counter()
                    frames = await self._query_frames(client)
                    timings["initial_query"] = perf_counter() - phase_started
                    if any(kind not in frames for kind in (0x7F, 0x16, 0x99)):
                        raise RuntimeError(
                            "Clock did not return all three status frames; no setting was written"
                        )

                    current = frames.get(frame_type)
                    if current is None:
                        raise RuntimeError("The required settings frame was not received")

                    outgoing = bytearray(current)
                    for index, value in changes.items():
                        outgoing[index] = value

                    # Amber's timer frame includes current date/time as well as
                    # timer values. Keep HA time current whenever a timer is edited.
                    if frame_type == 0x99:
                        now = dt_util.now()
                        outgoing[1:7] = bytes(
                            [now.second, now.minute, now.hour, now.day, now.month, now.year % 100]
                        )

                    phase_started = perf_counter()
                    await client.write_gatt_char(CHAR_UUID, bytes(outgoing), response=True)
                    timings["write"] = perf_counter() - phase_started

                    # A GATT acknowledgement alone does not prove that the clock applied the setting.
                    phase_started = perf_counter()
                    reported = await self._query_frames(client)
                    timings["verify_query"] = perf_counter() - phase_started
                    actual = reported.get(frame_type)
                    if actual is None or any(
                        actual[index] != value for index, value in changes.items()
                    ):
                        raise RuntimeError(
                            "The clock accepted the BLE write request but did not report "
                            "the requested setting on the follow-up query"
                        )

                    updated_data = self._with_pending_led_changes(self._decode(reported))
                    self.last_error = None
                finally:
                    if client is not None:
                        phase_started = perf_counter()
                        await client.disconnect()
                        timings["disconnect"] = perf_counter() - phase_started
        finally:
            timings["total"] = perf_counter() - total_started
            _LOGGER.info(
                "Nixie settings transaction timing (frame 0x%02X): lock %.2fs, "
                "connect %.2fs, initial query %.2fs, write %.2fs, verify query %.2fs, "
                "disconnect %.2fs, total %.2fs",
                frame_type,
                timings["lock_wait"],
                timings["connect"],
                timings["initial_query"],
                timings["write"],
                timings["verify_query"],
                timings["disconnect"],
                timings["total"],
            )

        if updated_data is not None:
            self.async_set_updated_data(updated_data)

    async def async_set_led_byte(self, index: int, value: int):
        """Change one LED-frame setting while preserving the other bytes."""
        await self.async_write_setting(0x7F, {index: value})

    async def async_set_switch_byte(self, index: int, value: int):
        """Change one switch-frame setting while preserving the other bytes."""
        await self.async_write_setting(0x16, {index: value})

    async def async_set_timer(self, index: int, hour: int, minute: int):
        """Change one timer while preserving the other timer values."""
        if index not in (7, 9, 11):
            raise ValueError("Invalid timer field")
        await self.async_write_setting(0x99, {index: minute, index + 1: hour})

    async def async_sync_time(self):
        """Query first, preserve timer bytes, then write current local date/time."""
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
