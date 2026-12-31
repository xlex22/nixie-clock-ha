# Nixie Clock BLE for Home Assistant

A Home Assistant custom integration for the **NixTime-W Wendy** Nixie clock, using Bluetooth Low Energy (BLE).

**Model identification:** the model name is transcribed from the product box as **NixTime-W Wendy**.

## Clock photos

| Front view | Rear / power connection |
|---|---|
| ![NixTime-W Wendy front view, with four illuminated tubes](docs/images/nixie-clock-front.webp) | ![Rear of the clock showing its circuit board and power connection](docs/images/nixie-clock-rear.webp) |

| Internal tube / PCB detail | Additional internal detail |
|---|---|
| ![Close-up of the tubes and internal PCB](docs/images/nixie-clock-internal-detail.webp) | ![Close-up detail through the transparent enclosure](docs/images/nixtime-w-model-detail.webp) |

## Companion WeChat Mini Program

The clock is also associated with a companion **WeChat Mini Program (小程序)** for phone-based control/configuration. This Home Assistant integration communicates directly with the clock over BLE. The WeChat Mini Program does not need to remain open for Home Assistant to read or change the clock settings.

The model name above is taken from the box marking supplied by the owner; the close-up photographs are included as visual hardware references.

## Features

- Connects through Home Assistant Bluetooth using the BLE retry connector.
- Queries and decodes the observed LED, switch and time frames.
- Groups the integration's entities under one **Nixie Clock** device in Home Assistant.
- Exposes diagnostics for protocol handshake and clock-reported settings.
- Provides an explicit **Sync time** button.
- Adds editable controls for LED brightness, four colour groups (hue and saturation), backlight mode, 12/24-hour format, mute, colon blink, remote lock, timer/alarm enable flags, and three timer times.
- Each settings change first queries all three frames, modifies only the requested byte(s), preserves reserved/unrelated settings, writes with response, and queries again to check that the clock reports the requested value.

## Tested status

The 0.2.0 integration has been tested by the owner with a NixTime-W Wendy clock:

- The diagnostic entities populated with settings matching the physical clock.
- Time synchronization worked.
- The available switches, selectors, brightness, colour groups and timer controls were tested and worked.

Brightness and colour-group sliders respond more slowly than toggles and selections. They currently require the guarded BLE read/write/readback flow; debouncing and batching are potential future improvements. Compatibility beyond the tested unit/model has not yet been established.

## BLE compatibility

The tested clock advertises as `NIXIE` and exposes:

- Service: `0000fff0-0000-1000-8000-00805f9b34fb`
- Characteristic: `0000fff1-0000-1000-8000-00805f9b34fb`
- Query frame: `23000000000000000000000000E8`

Protocol reference: [WangZhiYao/Amber](https://github.com/WangZhiYao/Amber). The frame definitions and settings mappings follow that project's protocol implementation.

## Installation

- **Home Assistant 2026.11 and newer:** install from the built-in **Settings → Marketplace** using **Add from link** and repository URL `https://github.com/xlex22/nixie-clock-ha`.
- **Home Assistant 2026.10 and older:** add this as a custom Integration repository in HACS.
- Manual installation is also documented.

See [INSTALL.md](INSTALL.md) for step-by-step installation, update and testing.

## First test after installation or update

1. Restart Home Assistant after installing the integration.
2. Open the **Nixie Clock** device page.
3. Check that the diagnostic values are populated.
4. Test a setting and confirm the physical clock responds.

The clock's observed RTC readback fields were zero, so verify time sync on the physical display, not by reading those RTC fields back.

## Safety and limitations

All edits are real BLE writes. The integration queries before each write, preserves unrelated/reserved bytes, and checks the clock's follow-up report. Change one value at a time when first testing a new firmware/model. If a write is not reflected in the follow-up report, the integration raises an error instead of silently treating the request as successful.

## License

No license has been assigned. Until one is added, standard copyright restrictions apply. The Amber project is a protocol reference and is not the author of this integration.
