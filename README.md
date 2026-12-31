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
- Retains a master **Brightness** number control and the backlight-mode select, 12/24-hour format, mute, colon blink, remote lock, timer/alarm enable flags, and three timer times.
- Preserves unrelated settings and reserved bytes when writing.
- Verifies settings with a follow-up query.

## Version 0.3.1 — digit names, simplified controls and diagnostics

The four native HS lights are now named **Hour first digit**, **Hour second digit**, **Minute first digit** and **Minute second digit**. Their existing unique IDs are preserved so Home Assistant can retain the entity registry entries. The eight raw hue/saturation number entities have been removed from the configuration controls; the native lights are now the colour-editing interface. The master **Brightness** number control remains available.

Version 0.3.1 also adds a **Refresh status** button for an immediate BLE status query and a diagnostic **Last successful refresh** timestamp. The five-minute automatic refresh, per-frame guarded writes, readback verification, shared-brightness behavior and quiet routine logging remain unchanged.

- LED settings writes wait for and verify the LED frame (`0x7F`) only.
- Switch settings writes wait for and verify the switch frame (`0x16`) only.
- Timer/time writes wait for and verify the time frame (`0x99`) only.
- The full three-frame refresh remains unchanged.
- Current frame bytes and unrelated/reserved settings are still preserved.
- Routine successful polls, writes and slider adjustments no longer emit timing or progress logs. Warnings and errors remain for actual communication or recovery problems.

A setting is still written only after the relevant current frame has been received, and the changed bytes are checked against the relevant follow-up response.

## Tested status

The owner confirmed that version 0.2.0 exposed ten populated entities and that time sync, settings, switches, timers, brightness and all four colour-group controls worked. The owner has also confirmed that the 0.3.0 native lighting interface works as expected. Version 0.3.1 adds digit-specific names, removes the redundant raw hue/saturation number entities and adds manual refresh diagnostics; those latest changes are committed and await physical validation.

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
| 0.4.0 | Presets, scenes and automation support |
| 1.0.0 | Testing, documentation and stable release |

The 0.3.0 native lighting interface has been physically confirmed. Version 0.3.1 implements digit-specific naming, simplified colour controls, diagnostics and manual refresh. The next planned milestone is 0.4.0: presets, scenes and automation support.

## Safety and limitations

All edits are real BLE writes. Settings writes query the clock for the relevant frame, preserve unrelated/reserved bytes in that frame, and verify the changed bytes with a follow-up query. The full three-frame read is retained for normal diagnostic refreshes. If a write is not reflected in the follow-up report, the integration raises an error rather than silently treating the request as successful.

The clock's observed RTC readback fields were zero, so verify time sync on the physical display rather than relying on RTC readback.

## License

No license has been assigned. Until one is added, standard copyright restrictions apply. The Amber project is a protocol reference and is not the author of this integration.
