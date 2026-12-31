# Installation and test instructions

This guide covers version **0.2.3** and the **NixTime-W Wendy** clock.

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

## Installation

### Home Assistant Marketplace (Home Assistant 2026.11 and newer)

1. Open **Settings → Marketplace**.
2. Select **Add from link**.
3. Enter `https://github.com/xlex22/nixie-clock-ha`.
4. Select **Add**. Choose **Integration** if prompted.
5. Open the repository entry in Marketplace and select **Install**.
6. Restart Home Assistant if requested.
7. Open **Settings → Devices & services → Add integration**.
8. Search for **Nixie Clock (FFF0 BLE)**.

### HACS (Home Assistant 2026.10 and older)

1. Open **HACS**.
2. Open the upper-right menu and select **Custom repositories**.
3. Add `https://github.com/xlex22/nixie-clock-ha`.
4. Select **Integration** as the category and add the repository.
5. Find **Nixie Clock BLE** in HACS and download it.
6. Restart Home Assistant.
7. Open **Settings → Devices & services → Add integration**.
8. Search for **Nixie Clock (FFF0 BLE)**.

### Manual installation

1. Download the repository using **Code → Download ZIP**.
2. Extract the archive.
3. Copy the repository's `custom_components/nixie_clock` directory into your Home Assistant configuration directory.
4. Confirm the final path is `/config/custom_components/nixie_clock/manifest.json`.
5. Restart Home Assistant and open **Settings → Devices & services → Add integration**.

## Updating from 0.2.2 to 0.2.3

Update the repository in Marketplace or HACS and restart Home Assistant. For manual installation, replace the existing `custom_components/nixie_clock` folder with the new version, then restart. Keep the existing config entry; do not remove and re-add the integration.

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

## Slider behaviour and performance logs in 0.2.3

Brightness and the four hue/saturation groups use a **650 ms trailing debounce**. Slider movements update the HA value immediately. After you stop moving the slider, the integration batches all pending LED settings into one frame, queries the clock, writes the frame and queries again to verify it.

Version 0.2.3 does not change this write sequence. It adds timing information so that slow writes can be diagnosed before changing the safeguards.

### Test

1. Keep the clock close to the Home Assistant Bluetooth adapter or proxy.
2. Confirm **Nixie Protocol handshake** reports `true`.
3. Change brightness by a noticeable amount and pause for two seconds.
4. Wait for the clock to respond.
5. Open **Settings → System → Logs** and find entries from `custom_components.nixie_clock`.
6. Repeat once with one hue/saturation control if needed.

### Log entries to look for

A successful slider update should produce:

- `Nixie LED debounce expired after ... seconds` — confirms the debounce scheduler fired.
- `Nixie status query received all 3 frames in ... seconds` — shows how quickly the clock answered.
- `Nixie settings transaction timing (frame 0x7F): ...` — breaks down the entire write into lock wait, connection, initial query, GATT write, verification query and disconnect.

An incomplete query logs a warning identifying which response frame types were missing.

**Please copy the complete transaction timing line and the two status-query timing lines** after a brightness change. Those measurements will tell us whether the delay comes from BLE connection establishment, notification delivery, the write itself or verification.

## Troubleshooting

- **No debounce log:** the slider entity is not reaching the coordinator; provide the entity ID and related logs.
- **Debounce log appears but no transaction timing line:** the BLE task may be waiting or failing; provide all nearby error logs.
- **Long connection time:** the BLE adapter/proxy connection path is the likely bottleneck.
- **Long query time:** inspect the three notification frames and any missing-frame warning.
- **Long write time:** inspect the GATT write/clock response.
- **Long verification query:** the clock may be applying the setting slowly or returning notifications late.

Do not repeatedly adjust the sliders while diagnosing; make one change, wait for the transaction to finish, and collect its logs. If a write is not confirmed or the display behaves unexpectedly, stop further LED tests.

When reporting a problem, include your Home Assistant Core version, install method, Bluetooth adapter/proxy details and the timing lines. Remove Bluetooth addresses and other personal information before posting logs publicly.

## Uninstallation

1. Remove the integration from **Settings → Devices & services**.
2. Remove `/config/custom_components/nixie_clock/` if installed manually.
3. Restart Home Assistant.
