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

## Features

- Connects through Home Assistant Bluetooth using the BLE retry connector.
- Queries and decodes the observed LED, switch and time frames.
- Groups the integration's entities under one **Nixie Clock** device in Home Assistant.
- Exposes diagnostics for protocol handshake, clock-reported settings and last successful refresh time.
- Provides **Refresh status** and **Sync time** buttons.
- Adds four native Home Assistant HS light entities for the clock digits: Hour first digit, Hour second digit, Minute first digit and Minute second digit.
- Provides built-in **Lighting preset** choices, while retaining independent native digit lights, master brightness and backlight mode.
- Supports native Home Assistant scenes and automations through standard light and select actions.
- Retains 12/24-hour format, mute, colon blink, remote lock, timer/alarm enable flags, and three timer times.
- Preserves unrelated settings and reserved bytes when writing.
- Verifies settings with a follow-up query.

## Version 0.4.0 — presets, scenes and automations

Version 0.4.0 adds a **Lighting preset** select with five built-in palettes: Warm white, Amber, Ice blue, Ocean gradient and Rainbow. Selecting a preset updates the hue and saturation bytes for all four digits in one debounced LED-frame write. It deliberately preserves the current master brightness and backlight animation mode.

The four digit lights remain native Home Assistant light entities. They can be added directly to Home Assistant scenes, controlled with the standard `light.turn_on` action, and used in automations. The Lighting preset select can also be called from automations using `select.select_option`. No custom scene or automation engine is introduced; Home Assistant's native capabilities handle those workflows.

Version 0.3.1's digit names, simplified controls, manual refresh button and last-refresh diagnostic remain unchanged. The five-minute polling, guarded BLE writes, readback verification, shared-brightness behavior and quiet routine logging are retained.

- LED settings writes wait for and verify the LED frame (`0x7F`) only.
- Switch settings writes wait for and verify the switch frame (`0x16`) only.
- Timer/time writes wait for and verify the time frame (`0x99`) only.
- The full three-frame refresh remains unchanged.
- Current frame bytes and unrelated/reserved settings are still preserved.
- Routine successful polls, writes and slider adjustments no longer emit timing or progress logs. Warnings and errors remain for actual communication or recovery problems.

A setting is still written only after the relevant current frame has been received, and the changed bytes are checked against the relevant follow-up response.

## Tested status

The owner has physically confirmed that the 0.3.0 native lighting interface and all 0.3.1 changes work as expected. Version 0.4.0 adds built-in colour presets and documents use of the native lights and preset select with Home Assistant scenes and automations. The new preset options and automation examples now need physical validation.

## BLE compatibility

The tested clock advertises as `NIXIE` and exposes:

- Service: `0000fff0-0000-1000-8000-00805f9b34fb`
- Characteristic: `0000fff1-0000-1000-8000-00805f9b34fb`
- Query frame: `23000000000000000000000000E8`

Protocol reference: [WangZhiYao/Amber](https://github.com/WangZhiYao/Amber).

## Installation

- **Home Assistant 2026.11 and newer:** install from the built-in **Settings → Marketplace** using **Add from link** and repository URL `https://github.com/xlex22/nixie-clock-ha`.
- **Home Assistant 2026.10 and older:** add this as a custom Integration repository in HACS.
- Manual installation is also documented.

See [INSTALL.md](INSTALL.md) for step-by-step installation and updates. See [CHANGELOG.md](CHANGELOG.md) for release notes.

## Proposed development order

| Version | Main improvement |
| ------- | ---------------- |
| 0.2.1 | Slider debounce and batched writes |
| 0.3.0 | Native lighting interface and colour groups |
| 0.3.1 | Diagnostics and manual refresh (implemented; physical validation pending) |
| 0.4.0 | Presets, scenes and automation support (implemented; physical validation pending) |
| 1.0.0 | Testing, documentation and stable release |

The 0.3.0 and 0.3.1 changes have been physically confirmed. Version 0.4.0 implements built-in presets and Home Assistant scene/automation guidance. The next planned milestone is 1.0.0: testing, documentation and stable release.

## Safety and limitations

All edits are real BLE writes. Settings writes query the clock for the relevant frame, preserve unrelated/reserved bytes in that frame, and verify the changed bytes with a follow-up query. The full three-frame read is retained for normal diagnostic refreshes. If a write is not reflected in the follow-up report, the integration raises an error rather than silently treating the request as successful.

The clock's observed RTC readback fields were zero, so verify time sync on the physical display rather than relying on RTC readback.

## License

No license has been assigned. Until one is added, standard copyright restrictions apply. The Amber project is a protocol reference and is not the author of this integration.
