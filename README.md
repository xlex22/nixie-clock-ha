# Nixie Clock BLE for Home Assistant

An experimental Home Assistant custom integration for compatible BLE NIXIE clocks using service `FFF0` and characteristic `FFF1`.

> **Status: experimental test build 0.2.0.** The 0.1.1 release was tested by one user for entity population and time sync. Settings writes in 0.2.0 are newly implemented and still need validation on the physical clock. Back up your HA configuration before testing.

## Features

- Connects through Home Assistant Bluetooth using the BLE retry connector.
- Queries and decodes the observed LED, switch and time frames.
- Groups the integration's entities under one **Nixie Clock** device in Home Assistant.
- Exposes diagnostics for protocol handshake and clock-reported settings.
- Provides an explicit **Sync time** button.
- Adds editable controls for LED brightness, four colour groups (hue and saturation), backlight mode, 12/24-hour format, mute, colon blink, remote lock, timer/alarm enable flags, and three timer times.
- Each settings change first queries all three frames, modifies only the requested byte(s), preserves reserved/unrelated settings, writes with response, and queries again to check that the clock reports the requested value.

## Compatibility

Based on a clock advertising as `NIXIE` with service `0000fff0-0000-1000-8000-00805f9b34fb`, characteristic `0000fff1-0000-1000-8000-00805f9b34fb`, and query frame `23000000000000000000000000E8`. Similar UUIDs alone do not guarantee compatibility.

Protocol reference: [WangZhiYao/Amber](https://github.com/WangZhiYao/Amber). The frame definitions and settings mappings follow that project's protocol implementation.

## Installation

- **Home Assistant 2026.11 and newer:** install from the built-in **Settings → Marketplace** using **Add from link** and repository URL `https://github.com/xlex22/nixie-clock-ha`.
- **Home Assistant 2026.10 and older:** add this as a custom Integration repository in HACS.
- Manual installation is also documented.

See [INSTALL.md](INSTALL.md) for step-by-step installation, update and testing.

## First test after updating to 0.2.0

1. Update the integration and restart Home Assistant.
2. Open the **Nixie Clock** device page.
3. Check that the existing diagnostic values are populated.
4. Test one low-impact switch setting first (for example, mute or colon blink) and confirm its reported sensor changes.
5. Test timer settings next.
6. Test backlight mode and brightness only after the switch/timer write path is confirmed.

**Important:** LED-frame writing has not yet been validated on this exact clock. An earlier manual LED-frame experiment changed the displayed clock time to 00:00 without changing the LED setting. The new implementation preserves the clock's reported LED reserved bytes and verifies the setting by querying again, but this does not remove the need for cautious testing. Time may need to be synchronized again if the clock display resets.

The clock's observed RTC readback fields were zero, so verify time sync on the physical display, not by reading those RTC fields back.

## Safety and limitations

All edits are real BLE writes. Change one value at a time and check the physical display. If a write is not reflected in the follow-up report, the integration raises an error instead of silently treating the request as successful. Stop and collect logs rather than repeatedly retrying an unverified command.

## License

No license has been assigned. Until one is added, standard copyright restrictions apply. The Amber project is a protocol reference and is not the author of this integration.
