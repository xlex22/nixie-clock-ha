# Nixie Clock BLE for Home Assistant

Experimental Home Assistant custom integration for compatible BLE NIXIE clocks using service `FFF0` and characteristic `FFF1`.

> **Status: experimental test build 0.1.0.** Not yet validated against the physical clock from Home Assistant. Back up your HA configuration before testing.

## Features

- Connects through Home Assistant Bluetooth.
- Sends the Amber-compatible query frame and decodes the observed LED, switch and time frames.
- Exposes diagnostic sensors for protocol state and clock settings.
- Provides an explicit **Sync time** button. It queries the clock first, preserves the six timer bytes received, then sends current Home Assistant local date/time.
- Does not write LED or switch configuration frames.

## Compatibility

Based on a clock advertising as `NIXIE` with service `0000fff0-0000-1000-8000-00805f9b34fb`, characteristic `0000fff1-0000-1000-8000-00805f9b34fb`, and query frame `23000000000000000000000000E8`. Similar UUIDs alone do not guarantee compatibility.

Protocol reference: [WangZhiYao/Amber](https://github.com/WangZhiYao/Amber).

## Installation

See [INSTALL.md](INSTALL.md) for manual installation and HACS custom-repository setup.

## First test

Install, restart Home Assistant, add **Nixie Clock (FFF0 BLE)** under **Settings → Devices & services**, inspect diagnostic entities, then press **Sync time** once and verify the physical display. The clock's observed RTC readback fields were zero, so verify time on the display.

## Safety and limitations

This integration is experimental. BLE coverage depends on the Home Assistant adapter or Bluetooth proxy. If handshake or sync fails, stop and collect logs rather than repeatedly sending commands. Do not send undocumented LED/switch writes.

## License

No license has been assigned. Until one is added, standard copyright restrictions apply. The Amber project is a protocol reference and is not the author of this integration.
