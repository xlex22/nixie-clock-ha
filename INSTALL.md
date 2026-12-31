# Installation and test instructions

This guide covers version **0.2.2** and the **NixTime-W Wendy** clock.

## Identifying the clock

The model name supplied from the product box is **NixTime-W Wendy**.

| Front view | Rear / power connection |
|---|---|
| ![NixTime-W Wendy front view](docs/images/nixie-clock-front.webp) | ![Rear of the clock with its circuit board and power connection](docs/images/nixie-clock-rear.webp) |

| Internal tube / PCB detail | Additional internal detail |
|---|---|
| ![Close-up of tubes and internal PCB](docs/images/nixie-clock-internal-detail.webp) | ![Internal detail through the transparent enclosure](docs/images/nixtime-w-model-detail.webp) |

### WeChat Mini Program

The clock is also associated with a companion **WeChat Mini Program (小程序)** for phone-based control/configuration. This integration communicates directly with the clock over Bluetooth Low Energy (BLE); the WeChat Mini Program does not need to remain open for Home Assistant control. Use the applet entry or QR code supplied with the clock to access the manufacturer's phone interface.

## Requirements

- Home Assistant with Bluetooth support.
- Bluetooth coverage between Home Assistant (or a Bluetooth proxy) and the clock.
- A compatible clock advertising as `NIXIE` and exposing service `FFF0` and characteristic `FFF1`.

## Option A — Home Assistant Marketplace (Home Assistant 2026.11 and newer)

1. Open **Settings → Marketplace**.
2. Select **Add from link**.
3. Enter `https://github.com/xlex22/nixie-clock-ha`.
4. Select **Add**. Choose **Integration** if prompted.
5. Open the repository entry in Marketplace and select **Install**.
6. Restart Home Assistant if requested.
7. Open **Settings → Devices & services → Add integration**.
8. Search for **Nixie Clock (FFF0 BLE)**.

## Option B — HACS (Home Assistant 2026.10 and older)

1. Open **HACS**.
2. Open the upper-right menu and select **Custom repositories**.
3. Add `https://github.com/xlex22/nixie-clock-ha`.
4. Select **Integration** as the category and add the repository.
5. Find **Nixie Clock BLE** in HACS and download it.
6. Restart Home Assistant.
7. Open **Settings → Devices & services → Add integration**.
8. Search for **Nixie Clock (FFF0 BLE)**.

## Option C — Manual installation

1. Download the repository using **Code → Download ZIP**.
2. Extract the archive.
3. Copy the repository's `custom_components/nixie_clock` directory into your Home Assistant configuration directory.
4. Confirm the final path is:

   ```text
   /config/custom_components/nixie_clock/manifest.json
   ```

5. Restart Home Assistant.
6. Add **Nixie Clock (FFF0 BLE)** under **Settings → Devices & services**.

## Updating from 0.2.1 to 0.2.2

Update the repository in Marketplace or HACS and restart Home Assistant. For manual installation, replace the existing `custom_components/nixie_clock` folder with the new version, then restart.

The config entry and existing entity IDs should be retained; do not remove and re-add the integration merely to update it.

## Available controls

### Backlight and colour

- **Brightness** — 0–255.
- **Group 1–4 hue** — 0–255 for each group.
- **Group 1–4 saturation** — 0–255 for each group.
- **Backlight mode** — Spectrum, Breath, Static, Marquee or Rainbow.

### Clock functions

- **Hour format** — 24-hour or 12-hour.
- **Mute**, **Blinking colon** and **Remote control lock**.
- **Timed power-off**, **Timed power-on** and **Alarm** enable switches.
- **Power-off time**, **Power-on time** and **Alarm time**.
- **Sync time** button.

## Slider behaviour in 0.2.2

Brightness and the four hue/saturation groups use a **650 ms trailing debounce**:

1. Each slider movement updates the displayed Home Assistant value immediately.
2. New movements within the debounce period reset the timer.
3. After 650 ms without another slider change, the coordinator's asyncio task starts the BLE batch.
4. All queued slider changes are combined into one LED frame, preserving any other LED settings and reserved bytes.
5. The integration sends the frame and queries again to verify the requested bytes.

This is a trailing debounce, not continuous live streaming. The LED update is sent after you pause moving the slider. Changes to different LED sliders made during the same debounce window are coalesced into the same frame. Changes made while a BLE batch is already running are retained for a separate subsequent batch.

Switches and option selections remain immediate and retain their existing query/write/readback path. Timer and time-sync operations are unchanged.

## First test after updating

Version 0.2.0's controls were tested and worked on the owner's NixTime-W Wendy clock. Version 0.2.1 did not trigger any LED slider writes in the first test. Version 0.2.2 replaces the timer scheduling mechanism; it has not yet been confirmed on the physical unit.

1. Keep the clock close to the Home Assistant Bluetooth adapter or proxy.
2. Confirm **Nixie Protocol handshake** reports `true`.
3. Enable debug logging for `custom_components.nixie_clock` if you need to inspect queued slider changes. In 0.2.2, a successful debounce expiry emits an INFO log: **Sending Nixie LED slider batch**.
4. Move the brightness slider and pause for at least one second.
5. Check whether the INFO log appears and whether the physical brightness changes.
6. Repeat with one hue/saturation slider.
7. Change two or more LED sliders in quick succession and check that all final values are applied.
8. Confirm the other LED groups, mode and clock display remain unchanged.
9. Test a toggle and mode selection to confirm they remain immediate.

### How to interpret the result

- **No batch INFO log:** the number entity's value-change handler or debounce task is not firing. Enable debug logging and provide the entity ID and any related logs.
- **Batch INFO log followed by an error:** the queue fired, but connection, protocol response or readback failed. Include the exception traceback.
- **Batch INFO log with no error, but no visible change:** report which slider was changed and the clock's reported value after a manual refresh. The next step is to compare the outgoing LED frame with the clock's response.

If a write is not confirmed or the display behaves unexpectedly, stop further LED tests and collect the Home Assistant logs. Do not repeatedly resend the same setting.

## Troubleshooting

- **Controls missing:** confirm the installed version is 0.2.2 and restart Home Assistant after the update.
- **Slider value changes in HA but not on the clock:** wait for the debounce period to complete and check for the INFO batch log.
- **Slider reverts:** the clock did not confirm the requested value; inspect the exception traceback and verify the physical setting.
- **Clock not discovered:** make sure it is powered on and nearby. A Bluetooth proxy may be needed if it is out of range.
- **Connection or handshake fails:** check Home Assistant logs and ensure a phone app is not holding the BLE connection.

When reporting a problem, include your Home Assistant Core version, install method, Bluetooth adapter/proxy details, the entity you adjusted and the resulting physical display behavior. Remove Bluetooth addresses and other personal information before posting logs publicly.

## Uninstallation

1. Remove the integration from **Settings → Devices & services**.
2. Remove `/config/custom_components/nixie_clock/` if installed manually.
3. Restart Home Assistant.
