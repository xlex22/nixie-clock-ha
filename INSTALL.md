# Installation and test instructions

This guide covers the experimental 0.1.0 build.

## Requirements

- Home Assistant with Bluetooth support.
- Bluetooth coverage between Home Assistant (or a Bluetooth proxy) and the clock.
- A compatible clock advertising as `NIXIE` and exposing service `FFF0` and characteristic `FFF1`.

## Option A — Home Assistant Marketplace (Home Assistant 2026.11 and newer)

Home Assistant 2026.11 introduced the built-in Marketplace, which replaces HACS. It uses the same repository format and `hacs.json` metadata.

1. Open **Settings → Marketplace**.
2. Select **Add from link** in the upper-right corner.
3. Enter `https://github.com/xlex22/nixie-clock-ha` under **GitHub link**.
4. Select **Add**. If prompted to choose a type, select **Integration**.
5. Open the repository entry in Marketplace and select **Install**.
6. Open **Settings → Devices & services → Add integration**.
7. Search for **Nixie Clock (FFF0 BLE)** and add the discovered clock. If discovery is unavailable, use the manual Bluetooth address step if offered.

Marketplace requires a public GitHub repository with `hacs.json` and the standard `custom_components/<domain>/` folder structure. See the [official Marketplace instructions](https://www.home-assistant.io/integrations/marketplace/#custom-repositories).

## Option B — HACS (Home Assistant 2026.10 and older)

1. Open **HACS**.
2. Open the upper-right menu and select **Custom repositories**.
3. Add `https://github.com/xlex22/nixie-clock-ha`.
4. Select **Integration** as the category and add the repository.
5. Find **Nixie Clock BLE** in HACS and download it.
6. Restart Home Assistant.
7. Open **Settings → Devices & services → Add integration**.
8. Search for **Nixie Clock (FFF0 BLE)** and add the discovered clock.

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

## First test

1. Keep the clock close to the Home Assistant Bluetooth adapter or proxy.
2. Confirm that the diagnostic entity **Nixie Protocol handshake** reports `true`.
3. Press **Nixie Sync time** once.
4. Verify the time on the physical clock display.

The clock's observed RTC notification fields were zero even after querying. Therefore, a successful time write cannot be confirmed by reading those RTC fields back; verify the physical display.

## Troubleshooting

- **Clock not discovered:** make sure it is powered on and nearby. Check **Settings → Devices & services → Bluetooth**. A Bluetooth proxy may be needed if the clock is out of range.
- **Connection or handshake fails:** check Home Assistant logs and ensure a phone app is not holding the BLE connection. Retry with the clock nearby.
- **Sync button reports an error:** do not repeatedly press it. Save the relevant Home Assistant logs and report the error.
- **Clock display does not update:** stop testing and collect logs. Do not send undocumented LED or switch frames.

When reporting a problem, include your Home Assistant Core version, install method, Bluetooth adapter/proxy details, and relevant log lines. Remove Bluetooth addresses and other personal information before posting logs publicly.

## Uninstallation

1. Remove the integration from **Settings → Devices & services**.
2. Remove `/config/custom_components/nixie_clock/` if installed manually.
3. Restart Home Assistant.
