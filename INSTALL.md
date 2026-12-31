# Installation and test instructions

This guide covers version **0.2.4** and the **NixTime-W Wendy** clock.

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

## Updating from 0.2.3 to 0.2.4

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

## What's changed in 0.2.4

The 0.2.3 log showed a query lasting 17.73 seconds which returned only the LED settings frame (`0x7F`); the switch (`0x16`) and time (`0x99`) frames were missing. The prior write logic required all three frames for every setting operation, so no LED write was attempted.

Version 0.2.4 now waits only for the response relevant to the operation:

- LED controls read and verify `0x7F).
- Switches read and verify `0x16).
- Timer controls and time sync read and verify `0x99).
- Normal diagnostic refresh still collects all three frames.

The current frame is still read before editing, unrelated bytes in that frame are preserved, and a follow-up query still verifies the change. The coordinator keeps the last reported values for unrelated entity groups instead of clearing them during a partial settings query.

The query logs now break down subscribe, query request, notification wait and unsubscribe durations, and show which response frame types were received. This should make the source of any remaining delay visible.

## First test after updating

Version 0.2.0's controls were confirmed working on the owner's NixTime-W Wendy clock. Version 0.2.4's per-frame query behavior needs a new physical test.

1. Keep the clock close to the Home Assistant Bluetooth adapter or proxy.
2. Confirm **Nixie Protocol handshake** reports `true`.
3. Change brightness by a noticeable amount and pause for two seconds.
4. Confirm that the physical brightness changes.
5. Change one hue or saturation value and pause.
6. Confirm that all other entities remain populated and retain their settings.
7. Test a switch and a timer to confirm those operations still work.
8. Check **Settings → System → Logs** for the Nixie query and transaction timing entries.

### Log entries to look for

A successful LED adjustment should show a query requiring only `[0x7F]`, followed by a verification query also requiring only `[0x7F]`. Look for:

- `Nixie status query for [0x7F] received required frame(s)...`
- `Nixie settings transaction timing (frame 0x7F): ...`

The query log reports how long was spent subscribing to notifications, writing the query frame, waiting for the required response, and unsubscribing.

If the query still takes many seconds, copy both query timing lines and the final transaction timing line. They will help isolate whether the delay is notification subscription, the BLE query write, response wait, notification shutdown, connection or write/readback.

## Troubleshooting

- **Controls missing:** confirm the installed version is 0.2.4 and restart Home Assistant after the update.
- **LED query receives no 0x7F frame:** stop adjusting sliders and provide the full query warning.
- **A write is not confirmed:** the integration checks the relevant frame after writing. Do not repeatedly retry the same setting.
- **Clock not discovered:** make sure it is powered on and nearby. A Bluetooth proxy may be needed if it is out of range.
- **Connection or handshake fails:** check Home Assistant logs and ensure a phone app is not holding the BLE connection.

When reporting a problem, include your Home Assistant Core version, install method, Bluetooth adapter/proxy details and the timing lines. Remove Bluetooth addresses and other personal information before posting logs publicly.

## Uninstallation

1. Remove the integration from **Settings → Devices & services**.
2. Remove `/config/custom_components/nixie_clock/` if installed manually.
3. Restart Home Assistant.
