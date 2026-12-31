# Installation and test instructions

This guide covers version **0.3.0** and the **NixTime-W Wendy** clock.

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

## Updating to 0.3.0

Update the repository in Marketplace or HACS and restart Home Assistant. For manual installation, replace the existing `custom_components/nixie_clock` folder with the new version, then restart. Keep the existing config entry; do not remove and re-add the integration.

## Available controls

### Native lighting

Four native Home Assistant light entities are provided: **Colour group 1–4**. Each supports hue, saturation and brightness through the standard light interface. Hue and saturation are independent per group; brightness is one shared master value on the clock, so adjusting brightness or turning off one group affects all four groups.

The original numeric entities remain available as advanced raw-byte controls:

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

## What's changed in 0.3.0

Version 0.3.0 adds four native Home Assistant HS lights for the clock's four colour groups. Hue and saturation are independent per group, while brightness is shared by the device. Native light changes use the existing 650 ms debounced LED queue and the established read-before-write and readback-verification process.

The release also retains the quieter logging introduced during housekeeping: routine BLE timing and slider progress messages are removed.

The per-frame query path retained from 0.2.4 waits only for the response relevant to each operation:

- LED controls read and verify `0x7F`.
- Switches read and verify `0x16`.
- Timer controls and time sync read and verify `0x99`.
- Normal diagnostic refresh still collects all three frames.

The current frame is still read before editing, unrelated bytes in that frame are preserved, and a follow-up query still verifies the change. The coordinator keeps the last reported values for unrelated entity groups instead of clearing them during a partial settings query.

Routine query timing, transaction timing and slider progress messages have been removed. Concise warnings and errors remain for actual BLE or recovery failures.

## First test after updating

The existing numeric LED controls and settings writes were confirmed working on the owner's NixTime-W Wendy clock before the native light entities were added. The new 0.3.0 light entities use the same guarded read/modify/write/readback path, but their Home Assistant colour conversion and shared-brightness behavior have not yet been physically validated.

1. Keep the clock close to the Home Assistant Bluetooth adapter or proxy.
2. Confirm **Nixie Protocol handshake** reports `true`.
3. Open each **Colour group 1–4** light and confirm its reported hue/saturation values.
4. Change the colour of one group and confirm the other three groups retain their colours.
5. Adjust brightness from one group and confirm that the shared master brightness changes for all four lights.
6. Turn one group off and confirm that the clock's shared backlight turns off for all groups; turn it back on and confirm all groups illuminate.
7. Confirm that the existing raw-byte number controls and backlight-mode select still work.
8. Test a switch and a timer to confirm those operations still work.
9. Check **Settings → System → Logs** only if a control fails or the handshake is incomplete.

Routine successful operations no longer produce query, transaction or slider progress messages. When reporting a failure, copy the concise Nixie warning/error message from the log.

## Troubleshooting

- **Controls missing:** confirm the installed version is 0.3.0 and restart Home Assistant after the update.
- **LED control fails:** stop adjusting sliders and copy the Nixie error message from the Home Assistant log.
- **A write is not confirmed:** the integration checks the relevant frame after writing. Do not repeatedly retry the same setting.
- **Clock not discovered:** make sure it is powered on and nearby. A Bluetooth proxy may be needed if it is out of range.
- **Connection or handshake fails:** check Home Assistant logs and ensure a phone app is not holding the BLE connection.

When reporting a problem, include your Home Assistant Core version, install method, Bluetooth adapter/proxy details and the relevant warning/error message. Remove Bluetooth addresses and other personal information before posting logs publicly.

## Uninstallation

1. Remove the integration from **Settings → Devices & services**.
2. Remove `/config/custom_components/nixie_clock/` if installed manually.
3. Restart Home Assistant.
