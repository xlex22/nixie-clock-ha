# Installation and test instructions

This guide covers the experimental 0.2.0 build.

## Requirements

- Home Assistant with Bluetooth support.
- Bluetooth coverage between Home Assistant (or a Bluetooth proxy) and the clock.
- A compatible clock advertising as `NIXIE` and exposing service `FFF0` and characteristic `FFF1`.

## Option A — Home Assistant Marketplace (Home Assistant 2026.11 and newer)

1. Open **Settings → Marketplace**.
2. Select **Add from link** in the upper-right corner.
3. Enter `https://github.com/xlex22/nixie-clock-ha` under **GitHub link**.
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

## Updating from 0.1.1 to 0.2.0

Update the repository in Marketplace or HACS and restart Home Assistant. For manual installation, replace the existing `custom_components/nixie_clock` folder with the new version, then restart.

After restart, open the **Nixie Clock** device page. The new editable controls should be grouped with the existing diagnostic entities.

## Available controls

### Backlight and colour

- **Brightness** — 0–255.
- **Group 1–4 hue** — 0–255 for each group.
- **Group 1–4 saturation** — 0–255 for each group.
- **Backlight mode** — Spectrum, Breath, Static, Marquee or Rainbow.

### Clock functions

- **Hour format** — 24-hour or 12-hour.
- **Mute**.
- **Blinking colon**.
- **Remote control lock**.
- **Timed power-off**, **Timed power-on** and **Alarm** enable switches.
- **Power-off time**, **Power-on time** and **Alarm time**.

The numeric hue/saturation values and the mode codes follow the Amber protocol definitions. The integration does not assume that the four saturation bytes are firmware-linked; each value is written independently.

## How writes are handled

For every changed setting, the integration:

1. Connects and subscribes to notifications.
2. Sends the known query frame.
3. Requires the LED, switch and time response frames before writing.
4. Changes only the requested byte(s) in the appropriate 14-byte frame.
5. Preserves reserved and unrelated settings from the latest clock report.
6. Uses a GATT write request and queries the clock again.
7. Confirms the changed byte(s) are reported before updating the entity state.

Changing a timer time also writes the current Home Assistant local date/time into the time frame, matching the reference app's timer-write behavior. The six timer bytes not being edited are preserved.

## First test — proceed one setting at a time

**Important:** LED-frame writing has not yet been validated on this exact clock. An earlier manual LED-frame experiment changed the displayed clock time to 00:00 without changing the LED setting. The new implementation preserves the two LED reserved bytes and checks the reported result, but use caution.

1. Keep the clock close to the Home Assistant Bluetooth adapter or proxy.
2. Confirm **Nixie Protocol handshake** reports `true`.
3. First test one low-impact switch, such as **Mute** or **Blinking colon**. Change it once and check both the physical display/behavior and the corresponding reported diagnostic sensor.
4. Test one timer time and confirm the clock reports the new time.
5. Only after those tests, try **Brightness** or **Backlight mode**.
6. If the displayed clock time resets, use **Sync time** after stopping further settings tests.

The clock's observed RTC notification fields were zero even after querying. Verify time sync on the physical display.

## Troubleshooting

- **Controls missing:** confirm the installed version is 0.2.0 and restart Home Assistant after the update.
- **Write not confirmed:** the integration checks the post-write response. If the requested value is not reported, it raises an error. Do not repeatedly retry the same setting.
- **Clock not discovered:** make sure it is powered on and nearby. A Bluetooth proxy may be needed if it is out of range.
- **Connection or handshake fails:** check Home Assistant logs and ensure a phone app is not holding the BLE connection.
- **Clock display changes unexpectedly:** stop editing settings, note which control was changed, and save the relevant logs.

When reporting a problem, include your Home Assistant Core version, install method, Bluetooth adapter/proxy details, the setting changed and the resulting physical display behavior. Remove Bluetooth addresses and other personal information before posting logs publicly.

## Uninstallation

1. Remove the integration from **Settings → Devices & services**.
2. Remove `/config/custom_components/nixie_clock/` if installed manually.
3. Restart Home Assistant.
