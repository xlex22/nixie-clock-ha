# Nixie Clock BLE for Home Assistant

An experimental Home Assistant custom integration for compatible BLE NIXIE clocks using service `FFF0` and characteristic `FFF1`.

> **Status: experimental test build 0.1.1.** The integration has not yet been validated from Home Assistant against the physical clock. Back up your HA configuration before testing.

## Features

- Connects through Home Assistant Bluetooth.
- Uses Home Assistant's BLE retry connector for more reliable connection establishment.
- Sends the Amber-compatible query frame and decodes the observed LED, switch and time frames.
- Exposes diagnostic sensors for protocol state and clock settings.
- Provides an explicit **Sync time** button. It queries the clock first, preserves the six timer bytes received, then sends current Home Assistant local date/time.
- Does not write LED or switch configuration frames.

## Compatibility

Based on a clock advertising as `NIXIE` with service `0000fff0-0000-1000-8000-00805f9b34fb`, characteristic `0000fff1-0000-1000-8000-00805f9b34fb`, and query frame `23000000000000000000000000E8`. Similar UUIDs alone do not guarantee compatibility.

Protocol reference: [WangZhiYao/Amber](https://github.com/WangZhiYao/Amber).

## Installation

- **Home Assistant 2026.11 and newer:** install from the built-in **Settings → Marketplace** using **Add from link** and repository URL `https://github.com/xlex22/nixie-clock-ha`.
- **Home Assistant 2026.10 and older:** add this as a custom Integration repository in HACS.
- Manual installation is also documented.

See [INSTALL.md](INSTALL.md) for step-by-step installation, first test, and troubleshooting.

## First test

Add **Nixie Clock (FFF0 BLE)** under **Settings → Devices & services** (after installing the files), check **Nixie Protocol handshake**, then press **Nixie Sync time** once and verify the physical display. The clock's observed RTC readback fields were zero, so verify time on the display.

## Safety and limitations

This integration is experimental. BLE coverage depends on the Home Assistant adapter or Bluetooth proxy. If handshake or sync fails, stop and collect logs rather than repeatedly sending commands. Do not send undocumented LED or switch writes.

## License

No license has been assigned. Until one is added, standard copyright restrictions apply. The Amber project is a protocol reference and is not the author of this integration.
